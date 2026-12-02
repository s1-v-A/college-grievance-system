from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models import Ticket


def track_ticket(db: Session, ticket_number: str) -> dict:
    ticket = db.scalar(
        select(Ticket)
        .where(Ticket.ticket_number == ticket_number)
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

    public_responses = [
        {
            "message": response.message,
            "created_at": response.created_at,
        }
        for response in sorted(
            ticket.responses,
            key=lambda response: (response.created_at, response.id),
        )
    ]
    return {
        "ticket_number": ticket.ticket_number,
        "department": ticket.department.name,
        "status": ticket.status,
        "priority": ticket.priority,
        "subject": ticket.subject,
        "created_at": ticket.created_at,
        "updated_at": ticket.updated_at,
        "responses": public_responses,
    }
