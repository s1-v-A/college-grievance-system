from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.public_tracking import (
    PublicTicketTrackingResponse,
    TicketTrackingRequest,
)
from app.services.public_tracking import track_ticket

router = APIRouter(prefix="/public/tickets", tags=["public ticket tracking"])


@router.post("/track", response_model=PublicTicketTrackingResponse)
def track(
    payload: TicketTrackingRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return track_ticket(db, payload.ticket_number)
