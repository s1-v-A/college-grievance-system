from fastapi import APIRouter, Depends, Query
from fastapi import HTTPException, status
from fastapi.responses import FileResponse
from pathlib import Path
from sqlalchemy.orm import Session

from app.core.auth import get_current_admin
from app.core.config import settings
from app.db.database import get_db
from app.models import Admin
from app.schemas.admin_ticket import (
    AdminTicketDetail,
    AdminTicketListItem,
    SubmitterType,
    TicketPriority,
    TicketPriorityUpdate,
    TicketResponseCreate,
    TicketResponseHistory,
    TicketStatus,
    TicketStatusUpdate,
)
from app.services.admin_ticket import (
    add_ticket_response,
    get_ticket,
    list_tickets,
    ticket_detail,
    ticket_list_item,
    update_ticket_priority,
    update_ticket_status,
)

router = APIRouter(prefix="/admin/tickets", tags=["admin tickets"])


@router.get("", response_model=list[AdminTicketListItem])
def list_admin_tickets(
    department_id: int | None = Query(default=None, ge=1),
    status: TicketStatus | None = None,
    priority: TicketPriority | None = None,
    submitter_type: SubmitterType | None = None,
    search: str | None = Query(default=None, max_length=255),
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    tickets = list_tickets(
        db,
        department_id=department_id,
        ticket_status=status.value if status else None,
        priority=priority.value if priority else None,
        submitter_type=submitter_type.value if submitter_type else None,
        search=search,
    )
    return [ticket_list_item(ticket) for ticket in tickets]


@router.get("/{ticket_id}", response_model=AdminTicketDetail)
def get_admin_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    return ticket_detail(get_ticket(db, ticket_id))


@router.patch("/{ticket_id}/priority", response_model=AdminTicketDetail)
def set_ticket_priority(
    ticket_id: int,
    payload: TicketPriorityUpdate,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    ticket = update_ticket_priority(db, ticket_id, payload.priority.value)
    return ticket_detail(get_ticket(db, ticket.id))


@router.patch("/{ticket_id}/status", response_model=AdminTicketDetail)
def set_ticket_status(
    ticket_id: int,
    payload: TicketStatusUpdate,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    ticket = update_ticket_status(db, ticket_id, payload.status.value)
    return ticket_detail(get_ticket(db, ticket.id))


@router.post(
    "/{ticket_id}/responses",
    response_model=TicketResponseHistory,
    status_code=201,
)
def create_ticket_response(
    ticket_id: int,
    payload: TicketResponseCreate,
    db: Session = Depends(get_db),
    admin: Admin = Depends(get_current_admin),
):
    return add_ticket_response(db, ticket_id, admin, payload.message)


@router.get("/{ticket_id}/attachment")
def download_ticket_attachment(
    ticket_id: int,
    db: Session = Depends(get_db),
    _: Admin = Depends(get_current_admin),
):
    ticket = get_ticket(db, ticket_id)
    if not ticket.attachment_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    storage_root = settings.attachment_storage_dir.resolve()
    try:
        path = Path(ticket.attachment_path).resolve()
        path.relative_to(storage_root)
    except (OSError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )
    if not path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Attachment not found",
        )

    return FileResponse(
        path,
        filename=ticket.attachment_original_name or "attachment",
        media_type=ticket.attachment_content_type or "application/octet-stream",
        headers={"X-Content-Type-Options": "nosniff"},
    )
