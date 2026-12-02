from fastapi import APIRouter, Depends, Request, status
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.grievance import (
    GrievanceSubmission,
    GrievanceSubmissionResponse,
)
from app.services.grievance import submit_grievance

router = APIRouter(prefix="/grievance", tags=["public grievances"])


@router.post(
    "/{department_token}/submit",
    response_model=GrievanceSubmissionResponse,
    status_code=status.HTTP_201_CREATED,
)
@router.post(
    "/{department_token}",
    response_model=GrievanceSubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
)
async def submit(
    department_token: str,
    request: Request,
    db: Session = Depends(get_db),
):
    if request.headers.get("content-type", "").lower().startswith("multipart/form-data"):
        form = await request.form()
        attachment = form.get("attachment")
        payload_data = {
            key: form.get(key)
            for key in (
                "submitter_type",
                "submitter_name",
                "submitter_email",
                "submitter_phone",
                "category",
                "subject",
                "description",
            )
        }
        try:
            payload = GrievanceSubmission.model_validate(payload_data)
        except ValidationError as exc:
            raise RequestValidationError(exc.errors()) from exc
    else:
        try:
            payload = GrievanceSubmission.model_validate(await request.json())
        except ValidationError as exc:
            raise RequestValidationError(exc.errors()) from exc
        attachment = None

    return await submit_grievance(db, department_token, payload, attachment)
