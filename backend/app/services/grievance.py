import secrets
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.department import Department
from app.models.ticket import Ticket
from app.schemas.grievance import GrievanceSubmission
from app.services.attachment import remove_attachment, save_attachment


def generate_unique_ticket_number(db: Session) -> str:
    while True:
        date_prefix = datetime.now(timezone.utc).strftime("%Y%m%d")
        ticket_number = f"GRV-{date_prefix}-{secrets.token_hex(8).upper()}"
        existing = db.scalar(
            select(Ticket).where(Ticket.ticket_number == ticket_number)
        )
        if existing is None:
            return ticket_number


def get_department_by_token(db: Session, department_token: str) -> Department:
    department = db.scalar(
        select(Department).where(Department.qr_token == department_token)
    )
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department grievance link not found",
        )
    return department


async def submit_grievance(
    db: Session,
    department_token: str,
    payload: GrievanceSubmission,
    attachment=None,
) -> Ticket:
    department = get_department_by_token(db, department_token)
    ticket_number = generate_unique_ticket_number(db)
    metadata = {}
    if attachment is not None and hasattr(attachment, "read"):
        metadata = await save_attachment(ticket_number, attachment)

    ticket = Ticket(
        ticket_number=ticket_number,
        department_id=department.id,
        submitter_type=payload.submitter_type.value,
        submitter_name=payload.submitter_name,
        submitter_email=str(payload.submitter_email) if payload.submitter_email else None,
        submitter_phone=payload.submitter_phone,
        category=payload.category,
        subject=payload.subject,
        description=payload.description,
        status="Submitted",
        **metadata,
    )
    db.add(ticket)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        remove_attachment(metadata)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not generate a unique ticket number",
        ) from exc
    db.refresh(ticket)
    return ticket
