import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.auth import get_current_admin
from app.core.config import settings
from app.db.database import Base, get_db
from app.main import app
from app.models import Admin, Department, Ticket


@pytest.fixture()
def attachment_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    temp_directory = tempfile.TemporaryDirectory()
    settings.attachment_storage_dir = Path(temp_directory.name)

    with Session(engine) as db:
        admin = Admin(
            name="Attachment Admin",
            email="attachment-admin@example.com",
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
            ticket_number="GRV-20261202-ATTACHMENT01",
            department_id=department.id,
            submitter_type="Student",
            submitter_name="Attachment Student",
            category="Student Support",
            description="Testing secure attachment storage.",
            status="Submitted",
            attachment_original_name="document.pdf",
            attachment_stored_name="stored-document.pdf",
            attachment_content_type="application/pdf",
            attachment_size=11,
            attachment_path=str(settings.attachment_storage_dir / "document.pdf"),
        )
        db.add(ticket)
        db.flush()
        attachment_path = settings.attachment_storage_dir / "document.pdf"
        attachment_path.write_bytes(b"%PDF-1.4-test")
        db.commit()
        admin_id = admin.id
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
        yield client, engine, ticket_id, temp_directory

    app.dependency_overrides.clear()
    settings.attachment_storage_dir = Path("/var/lib/college-grievance-system/attachments")
    temp_directory.cleanup()
    Base.metadata.drop_all(engine)
    engine.dispose()


def multipart_payload():
    return {
        "submitter_type": (None, "Student"),
        "submitter_name": (None, "Upload Student"),
        "submitter_email": (None, "upload@example.com"),
        "category": (None, "Student Support"),
        "description": (None, "A valid PDF attachment is included with this grievance."),
    }


def test_valid_multipart_attachment_upload(attachment_client):
    client, engine, _, temp_directory = attachment_client
    payload = multipart_payload()
    payload.pop("submitter_name")
    payload["department_id"] = (None, "1")
    payload["attachment"] = (
        "untrusted-name.pdf",
        b"%PDF-1.4-valid-document",
        "application/pdf",
    )

    response = client.post(
        "/grievance",
        files=payload,
    )

    assert response.status_code == 201
    body = response.json()
    assert body["ticket_number"].startswith("GRV-")

    with Session(engine) as db:
        ticket = db.scalar(
            select(Ticket).where(Ticket.ticket_number == body["ticket_number"])
        )
        assert ticket is not None
        assert ticket.submitter_name is None
        assert ticket.attachment_original_name == "untrusted-name.pdf"
        assert ticket.attachment_stored_name.endswith(".pdf")
        assert ticket.attachment_content_type == "application/pdf"
        assert ticket.attachment_size > 0
        assert ticket.attachment_path
        assert Path(ticket.attachment_path).is_file()
        assert ticket.attachment_stored_name != "untrusted-name.pdf"


def test_invalid_attachment_type_is_rejected(attachment_client):
    client, _, _, _ = attachment_client
    payload = multipart_payload()
    payload["department_id"] = (None, "1")
    payload["attachment"] = (
        "malware.exe",
        b"MZ\x90\x00executable",
        "application/x-msdownload",
    )

    response = client.post(
        "/grievance",
        files=payload,
    )

    assert response.status_code == 415


def test_attachment_content_mismatch_is_rejected(attachment_client):
    client, _, _, _ = attachment_client
    payload = multipart_payload()
    payload["department_id"] = (None, "1")
    payload["attachment"] = (
        "document.pdf",
        b"plain text but claimed to be pdf",
        "application/pdf",
    )

    response = client.post(
        "/grievance",
        files=payload,
    )

    assert response.status_code == 400


def test_oversized_attachment_is_rejected(attachment_client):
    client, _, _, _ = attachment_client
    payload = multipart_payload()
    payload["department_id"] = (None, "1")
    payload["attachment"] = (
        "large.pdf",
        b"%PDF-" + (b"0" * (settings.attachment_max_bytes + 1)),
        "application/pdf",
    )

    response = client.post(
        "/grievance",
        files=payload,
    )

    assert response.status_code == 413


def test_admin_attachment_download_requires_authentication(attachment_client):
    client, _, ticket_id, _ = attachment_client

    app.dependency_overrides.pop(get_current_admin)
    try:
        response = client.get(f"/admin/tickets/{ticket_id}/attachment")
        assert response.status_code == 401
    finally:
        app.dependency_overrides[get_current_admin] = lambda: None


def test_admin_attachment_download_is_allowed(attachment_client):
    client, _, ticket_id, _ = attachment_client

    response = client.get(f"/admin/tickets/{ticket_id}/attachment")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/pdf")
    assert response.content == b"%PDF-1.4-test"
