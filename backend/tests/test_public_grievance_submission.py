import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db.database import Base, get_db
from app.main import app
from app.models import Department, Ticket


@pytest.fixture()
def grievance_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        department = Department(
            name="Student Services",
            code="STUDENT",
            description="Student support",
        )
        db.add(department)
        db.commit()
        department_id = department.id

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, engine, department_id

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def valid_submission():
    return {
        "department_id": 1,
        "submitter_type": "Student",
        "submitter_name": "Test Student",
        "submitter_email": "student@example.com",
        "submitter_phone": "+1 555 123 4567",
        "category": "Academic",
        "description": "The published course schedule has an incorrect room assignment.",
    }


def test_public_submission_without_authentication(grievance_client):
    client, _, department_id = grievance_client

    response = client.post(
        "/grievance",
        json=valid_submission(),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["ticket_number"].startswith("GRV-")
    assert body["department_id"] == department_id
    assert body["submitter_type"] == "Student"
    assert body["status"] == "Submitted"
    assert set(body) == {
        "id",
        "ticket_number",
        "department_id",
        "submitter_type",
        "status",
        "created_at",
    }


def test_public_submission_rejects_multipart(grievance_client):
    client, engine, _ = grievance_client

    response = client.post(
        "/grievance",
        files={"description": (None, "A grievance submitted as multipart data.")},
    )

    assert response.status_code == 422
    with Session(engine) as db:
        assert db.query(Ticket).count() == 0


def test_public_submission_accepts_optional_name(grievance_client):
    client, _, _ = grievance_client
    payload = valid_submission()
    payload["submitter_type"] = "Teacher"
    payload.pop("submitter_name")

    response = client.post("/grievance", json=payload)

    assert response.status_code == 201
    assert response.json()["submitter_type"] == "Teacher"
    with Session(grievance_client[1]) as db:
        ticket = db.query(Ticket).filter_by(ticket_number=response.json()["ticket_number"]).one()
        assert ticket.submitter_name is None


def test_public_submission_normalizes_blank_name_and_email(grievance_client):
    client, engine, _ = grievance_client
    payload = valid_submission()
    payload["submitter_name"] = " "
    payload["submitter_email"] = ""

    response = client.post("/grievance", json=payload)

    assert response.status_code == 201
    with Session(engine) as db:
        ticket = db.query(Ticket).filter_by(ticket_number=response.json()["ticket_number"]).one()
        assert ticket.submitter_name is None
        assert ticket.submitter_email is None


def test_unknown_department_id_returns_404(grievance_client):
    client, _, _ = grievance_client
    payload = valid_submission()
    payload["department_id"] = 99999

    response = client.post("/grievance", json=payload)

    assert response.status_code == 404
    assert response.json()["detail"] == "Department not found"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("department_id", 0),
        ("submitter_type", "Staff"),
        ("category", ""),
        ("description", "short"),
        ("submitter_email", "not-an-email"),
        ("submitter_phone", "abc"),
    ],
)
def test_invalid_submission_fields_return_validation_error(
    grievance_client,
    field,
    value,
):
    client, _, _ = grievance_client
    payload = valid_submission()
    payload[field] = value

    response = client.post("/grievance", json=payload)

    assert response.status_code == 422


def test_ticket_number_collision_returns_conflict(grievance_client, monkeypatch):
    client, engine, department_id = grievance_client

    with Session(engine) as db:
        db.add(
            Ticket(
                ticket_number="GRV-COLLISION",
                department_id=department_id,
                submitter_type="Student",
                submitter_name="Existing Student",
                category="Academic",
                description="Existing description",
                status="Submitted",
            )
        )
        db.commit()

    monkeypatch.setattr(
        "app.services.grievance.generate_unique_ticket_number",
        lambda db: "GRV-COLLISION",
    )

    response = client.post("/grievance", json=valid_submission())

    assert response.status_code == 409


def test_public_department_discovery(grievance_client):
    client, _, department_id = grievance_client

    listed = client.get("/public/departments")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == department_id
    assert listed.json()[0]["name"] == "Student Services"
    assert set(listed.json()[0]) == {"id", "name", "code", "description"}


def test_department_specific_public_routes_are_removed(grievance_client):
    client, _, _ = grievance_client

    department_lookup = client.get("/public/departments/old-token")
    token_submission = client.post(
        "/grievance/old-token/submit",
        json=valid_submission(),
    )

    assert department_lookup.status_code == 404
    assert token_submission.status_code == 404


def test_global_grievance_url_uses_public_base_url(grievance_client, monkeypatch):
    client, _, _ = grievance_client
    monkeypatch.setattr(settings, "public_base_url", "https://grievances.example.edu/")

    response = client.get("/public/departments/grievance-url")

    assert response.status_code == 200
    assert response.json()["url"] == "https://grievances.example.edu/grievance"
