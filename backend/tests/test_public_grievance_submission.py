import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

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
            qr_token="public-department-token",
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
        "submitter_type": "Student",
        "submitter_name": "Test Student",
        "submitter_email": "student@example.com",
        "submitter_phone": "+1 555 123 4567",
        "category": "Academic",
        "subject": "Course schedule issue",
        "description": "The published course schedule has an incorrect room assignment.",
        "attachment": "pending-upload-placeholder",
    }


def test_public_submission_without_authentication(grievance_client):
    client, _, department_id = grievance_client

    response = client.post(
        "/grievance/public-department-token/submit",
        json=valid_submission(),
    )

    assert response.status_code == 201
    body = response.json()
    assert body["ticket_number"].startswith("GRV-")
    assert body["department_id"] == department_id
    assert body["submitter_type"] == "Student"
    assert body["status"] == "Submitted"


def test_public_submission_alias_route(grievance_client):
    client, _, _ = grievance_client
    payload = valid_submission()
    payload["submitter_type"] = "Teacher"

    response = client.post(
        "/grievance/public-department-token",
        json=payload,
    )

    assert response.status_code == 201
    assert response.json()["submitter_type"] == "Teacher"


def test_unknown_department_token_returns_404(grievance_client):
    client, _, _ = grievance_client

    response = client.post(
        "/grievance/unknown-token/submit",
        json=valid_submission(),
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Department grievance link not found"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("submitter_type", "Staff"),
        ("submitter_name", ""),
        ("category", ""),
        ("subject", "short"),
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

    response = client.post(
        "/grievance/public-department-token/submit",
        json=payload,
    )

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
                subject="Existing subject",
                description="Existing description",
                status="Submitted",
            )
        )
        db.commit()

    monkeypatch.setattr(
        "app.services.grievance.generate_unique_ticket_number",
        lambda db: "GRV-COLLISION",
    )

    response = client.post(
        "/grievance/public-department-token/submit",
        json=valid_submission(),
    )

    assert response.status_code == 409


def test_public_department_discovery(grievance_client):
    client, _, department_id = grievance_client

    listed = client.get("/public/departments")
    assert listed.status_code == 200
    assert listed.json()[0]["id"] == department_id
    assert listed.json()[0]["name"] == "Student Services"
    assert "qr_token" in listed.json()[0]

    details = client.get("/public/departments/public-department-token")
    assert details.status_code == 200
    assert details.json()["code"] == "STUDENT"

    missing = client.get("/public/departments/missing-token")
    assert missing.status_code == 404
