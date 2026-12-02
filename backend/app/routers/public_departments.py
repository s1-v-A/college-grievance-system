from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.public_department import PublicDepartment
from app.services.public_department import (
    get_public_department,
    list_public_departments,
)

router = APIRouter(prefix="/public/departments", tags=["public departments"])


@router.get("", response_model=list[PublicDepartment])
def list_departments(db: Session = Depends(get_db)):
    return list_public_departments(db)


@router.get("/{qr_token}", response_model=PublicDepartment)
def get_department(qr_token: str, db: Session = Depends(get_db)):
    return get_public_department(db, qr_token)
