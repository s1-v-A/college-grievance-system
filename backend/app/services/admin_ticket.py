from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Admin, Department, Ticket, TicketResponse


def get_ticket(db: Session, ticket_id: int) -> Ticket:
    ticket = db.scalar(
        select(Ticket)
        .where(Ticket.id == ticket_id)
        .options(
            selectinload(Ticket.department),
            selectinload(Ticket.responses),
        )
    )
    if ticket is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )
    return ticket


def list_tickets(
    db: Session,
    department_id: int | None = None,
    ticket_status: str | None = None,
    priority: str | None = None,
    submitter_type: str | None = None,
    search: str | None = None,
) -> list[Ticket]:
    statement = select(Ticket).options(selectinload(Ticket.department))

    if department_id is not None:
        statement = statement.where(Ticket.department_id == department_id)
    if ticket_status is not None:
        statement = statement.where(Ticket.status == ticket_status)
    if priority is not None:
        statement = statement.where(Ticket.priority == priority)
    if submitter_type is not None:
        statement = statement.where(Ticket.submitter_type == submitter_type)
    if search:
        pattern = f"%{search.strip()}%"
        statement = statement.where(
            Ticket.ticket_number.ilike(pattern)
            | Ticket.submitter_name.ilike(pattern)
            | Ticket.subject.ilike(pattern)
        )

    statement = statement.order_by(Ticket.created_at.desc(), Ticket.id.desc())
    return list(db.scalars(statement))


def ticket_list_item(ticket: Ticket) -> dict:
    return {
        "id": ticket.id,
        "ticket_number": ticket.ticket_number,
        "department_id": ticket.department_id,
        "department_name": ticket.department.name,
        "submitter_type": ticket.submitter_type,
        "submitter_name": ticket.submitter_name,
        "category": ticket.category,
        "subject": ticket.subject,
        "priority": ticket.priority,
        "status": ticket.status,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
    }


def ticket_detail(ticket: Ticket) -> dict:
    return {
        "id": ticket.id,
        "ticket_number": ticket.ticket_number,
        "department_id": ticket.department_id,
        "department_name": ticket.department.name,
        "submitter_type": ticket.submitter_type,
        "submitter_name": ticket.submitter_name,
        "submitter_email": ticket.submitter_email,
        "submitter_phone": ticket.submitter_phone,
        "category": ticket.category,
        "subject": ticket.subject,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": ticket.status,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
        "responses": sorted(
            ticket.responses,
            key=lambda response: (response.created_at, response.id),
        ),
        "attachment_original_name": ticket.attachment_original_name,
        "attachment_content_type": ticket.attachment_content_type,
        "attachment_size": ticket.attachment_size,
    }


def update_ticket_priority(db: Session, ticket_id: int, priority: str) -> Ticket:
    ticket = get_ticket(db, ticket_id)
    ticket.priority = priority
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket_status(db: Session, ticket_id: int, ticket_status: str) -> Ticket:
    ticket = get_ticket(db, ticket_id)
    ticket.status = ticket_status
    db.commit()
    db.refresh(ticket)
    return ticket


def add_ticket_response(
    db: Session,
    ticket_id: int,
    admin: Admin,
    message: str,
) -> TicketResponse:
    ticket = get_ticket(db, ticket_id)
    response = TicketResponse(
        ticket_id=ticket.id,
        admin_id=admin.id,
        message=message,
    )
    db.add(response)
    db.commit()
    db.refresh(response)
    return response
