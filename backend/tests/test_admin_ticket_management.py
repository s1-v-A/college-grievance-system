import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.auth import get_current_admin
from app.db.database import Base, get_db
from app.main import app
from app.models import Admin, Department, Ticket


@pytest.fixture()
def ticket_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        admin = Admin(
            name="Ticket Admin",
            email="ticket-admin@example.com",
            password_hash="unused-test-hash",
        )
        department = Department(
            name="Academic Office",
            code="ACA",
            description="Academic support",
        )
        db.add_all([admin, department])
        db.flush()

        ticket = Ticket(
            ticket_number="GRV-20261202-00000001",
            department_id=department.id,
            submitter_type="Student",
            submitter_name="Alex Student",
            submitter_email="alex@example.com",
            submitter_phone="+1 555 123 4567",
            category="Academic",
            description="The timetable contains an incorrect room assignment.",
            priority="Medium",
            status="Submitted",
        )
        db.add(ticket)
        db.commit()
        admin_id = admin.id
        department_id = department.id
        ticket_id = ticket.id

    def override_get_db():
        with Session(engine) as db:
            yield db

    def override_get_admin():
        with Session(engine) as db:
            return db.get(Admin, admin_id)

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_admin] = override_get_admin

    with TestClient(app) as client:
        yield client, department_id, ticket_id

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_admin_ticket_routes_require_authentication(ticket_client):
    client, _, _ = ticket_client
    app.dependency_overrides.pop(get_current_admin)
    try:
        response = client.get("/admin/tickets")
        assert response.status_code == 401
    finally:
        app.dependency_overrides[get_current_admin] = lambda: None


def test_list_and_get_ticket_details(ticket_client):
    client, department_id, ticket_id = ticket_client

    listed = client.get(
        "/admin/tickets",
        params={
            "department_id": department_id,
            "status": "Submitted",
            "priority": "Medium",
            "submitter_type": "Student",
            "search": "Alex",
        },
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["ticket_number"] == "GRV-20261202-00000001"

    details = client.get(f"/admin/tickets/{ticket_id}")
    assert details.status_code == 200
    assert details.json()["department_name"] == "Academic Office"
    assert details.json()["responses"] == []
    assert not any(key.startswith("attachment_") for key in details.json())
    assert not any(key.startswith("attachment_") for key in listed.json()[0])


def test_unknown_ticket_returns_404(ticket_client):
    client, _, _ = ticket_client

    response = client.get("/admin/tickets/999999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found"


def test_update_priority_and_status(ticket_client):
    client, _, ticket_id = ticket_client

    priority = client.patch(
        f"/admin/tickets/{ticket_id}/priority",
        json={"priority": "Urgent"},
    )
    assert priority.status_code == 200
    assert priority.json()["priority"] == "Urgent"

    ticket_status = client.patch(
        f"/admin/tickets/{ticket_id}/status",
        json={"status": "Under Review"},
    )
    assert ticket_status.status_code == 200
    assert ticket_status.json()["status"] == "Under Review"


def test_invalid_priority_status_and_filter_values(ticket_client):
    client, _, ticket_id = ticket_client

    priority = client.patch(
        f"/admin/tickets/{ticket_id}/priority",
        json={"priority": "Critical"},
    )
    assert priority.status_code == 422

    ticket_status = client.patch(
        f"/admin/tickets/{ticket_id}/status",
        json={"status": "Waiting"},
    )
    assert ticket_status.status_code == 422

    filtered = client.get("/admin/tickets", params={"status": "Waiting"})
    assert filtered.status_code == 422


def test_add_admin_response_and_return_history(ticket_client):
    client, _, ticket_id = ticket_client

    response = client.post(
        f"/admin/tickets/{ticket_id}/responses",
        json={"message": "The timetable is currently under review."},
    )
    assert response.status_code == 201
    assert response.json()["message"] == "The timetable is currently under review."

    details = client.get(f"/admin/tickets/{ticket_id}")
    assert details.status_code == 200
    assert len(details.json()["responses"]) == 1
    assert details.json()["responses"][0]["admin_id"] == 1


def test_empty_admin_response_is_invalid(ticket_client):
    client, _, ticket_id = ticket_client

    response = client.post(
        f"/admin/tickets/{ticket_id}/responses",
        json={"message": " "},
    )

    assert response.status_code == 422
