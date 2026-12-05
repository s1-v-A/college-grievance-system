import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app
from app.models import Admin, Department, Ticket, TicketResponse


@pytest.fixture()
def tracking_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    ticket_number = "GRV-20261202-1234567890ABCDEF"
    with Session(engine) as db:
        admin = Admin(
            name="Tracking Admin",
            email="tracking-admin@example.com",
            password_hash="unused-test-hash",
        )
        department = Department(
            name="Student Affairs",
            code="SA",
            description="Student support",
        )
        db.add_all([admin, department])
        db.flush()

        ticket = Ticket(
            ticket_number=ticket_number,
            department_id=department.id,
            submitter_type="Student",
            submitter_name="Private Student",
            submitter_email="private@example.com",
            submitter_phone="+1 555 987 6543",
            category="Student Support",
            description="Private issue description",
            priority="High",
            status="Responded",
        )
        db.add(ticket)
        db.flush()

        db.add(
            TicketResponse(
                ticket_id=ticket.id,
                admin_id=admin.id,
                message="A maintenance team has been assigned.",
            )
        )
        db.commit()

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, ticket_number

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_public_ticket_tracking(tracking_client):
    client, ticket_number = tracking_client

    response = client.post(
        "/public/tickets/track",
        json={"ticket_number": ticket_number.lower()},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ticket_number"] == ticket_number
    assert body["department"] == "Student Affairs"
    assert body["status"] == "Responded"
    assert body["priority"] == "High"
    assert set(body) == {
        "ticket_number",
        "department",
        "status",
        "priority",
        "created_at",
        "updated_at",
        "responses",
    }
    assert len(body["responses"]) == 1
    assert body["responses"][0]["message"] == "A maintenance team has been assigned."
    assert "admin_id" not in body["responses"][0]

    assert "submitter_email" not in body
    assert "submitter_phone" not in body
    assert "submitter_name" not in body
    assert "description" not in body
    assert response.headers["cache-control"] == "no-store"


def test_unknown_ticket_returns_generic_404(tracking_client):
    client, _ = tracking_client

    response = client.post(
        "/public/tickets/track",
        json={"ticket_number": "GRV-20261202-FFFFFFFFFFFFFFFF"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


@pytest.mark.parametrize(
    "ticket_number",
    [
        "",
        "12345",
        "GRV-invalid",
        "GRV-20261202-XYZ",
    ],
)
def test_invalid_ticket_number_is_rejected(tracking_client, ticket_number):
    client, _ = tracking_client

    response = client.post(
        "/public/tickets/track",
        json={"ticket_number": ticket_number},
    )

    assert response.status_code == 422
