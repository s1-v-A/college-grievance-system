from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.department import Department


def list_public_departments(db: Session) -> list[Department]:
    return list(db.scalars(select(Department).order_by(Department.name.asc())))


def get_public_department(db: Session, qr_token: str) -> Department:
    department = db.scalar(
        select(Department).where(Department.qr_token == qr_token)
    )
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )
    return department
