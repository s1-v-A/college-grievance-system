from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.grievance import GrievanceSubmission, GrievanceSubmissionResponse
from app.services.grievance import submit_grievance

router = APIRouter(prefix="/grievance", tags=["public grievances"])


@router.post(
    "",
    response_model=GrievanceSubmissionResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit(
    payload: GrievanceSubmission,
    db: Session = Depends(get_db),
):
    return submit_grievance(db, payload)
