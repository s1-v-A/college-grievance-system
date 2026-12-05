from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from app.db.database import Base
import app.models  # noqa: F401
from app.models import Admin, Department, Ticket, TicketResponse


def test_initial_schema_tables_and_constraints():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)

    inspector = inspect(engine)
    assert set(inspector.get_table_names()) == {
        "admins",
        "departments",
        "tickets",
        "ticket_responses",
    }
    ticket_columns = {column["name"]: column for column in inspector.get_columns("tickets")}
    assert ticket_columns["submitter_name"]["nullable"]

    with Session(engine) as db:
        admin = Admin(name="Administrator", email="admin@example.com", password_hash="not-used")
        department = Department(name="IT", code="IT", description="IT support")
        ticket = Ticket(
            ticket_number="CGS-000001",
            department=department,
            submitter_type="Student",
            category="Academic",
            description="Test description",
            status="Submitted",
        )
        response = TicketResponse(ticket=ticket, admin=admin, message="Acknowledged")

        db.add_all([admin, department, ticket, response])
        db.commit()

        assert db.get(Admin, admin.id).email == "admin@example.com"
        assert db.get(Department, department.id).code == "IT"
        assert db.get(Ticket, ticket.id).status == "Submitted"
        assert db.get(Ticket, ticket.id).submitter_name is None
        assert db.get(TicketResponse, response.id).message == "Acknowledged"
