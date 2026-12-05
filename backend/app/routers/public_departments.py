from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.schemas.public_department import PublicDepartment, PublicGrievanceUrl
from app.services.public_department import list_public_departments

router = APIRouter(prefix="/public/departments", tags=["public departments"])


@router.get("", response_model=list[PublicDepartment])
def list_departments(db: Session = Depends(get_db)):
    return list_public_departments(db)


@router.get("/grievance-url", response_model=PublicGrievanceUrl)
def get_global_grievance_url():
    return PublicGrievanceUrl(
        url=f"{settings.public_base_url.rstrip('/')}/grievance",
    )
