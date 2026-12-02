import secrets

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.department import Department
from app.schemas.department import DepartmentCreate, DepartmentUpdate


def public_grievance_url(token: str) -> str:
    return f"{settings.public_base_url.rstrip('/')}/grievance/{token}"


def generate_unique_qr_token(db: Session) -> str:
    while True:
        token = secrets.token_urlsafe(32)
        existing = db.scalar(select(Department).where(Department.qr_token == token))
        if existing is None:
            return token


def department_response(department: Department) -> dict:
    return {
        "id": department.id,
        "name": department.name,
        "code": department.code,
        "description": department.description,
        "qr_token": department.qr_token,
        "grievance_url": public_grievance_url(department.qr_token),
        "created_at": department.created_at,
        "updated_at": department.updated_at,
    }


def ensure_code_available(db: Session, code: str, department_id: int | None = None) -> None:
    statement = select(Department).where(func.lower(Department.code) == code.lower())
    if department_id is not None:
        statement = statement.where(Department.id != department_id)
    if db.scalar(statement) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A department with this code already exists",
        )


def create_department(db: Session, payload: DepartmentCreate) -> Department:
    ensure_code_available(db, payload.code)
    department = Department(
        name=payload.name,
        code=payload.code,
        description=payload.description,
        qr_token=generate_unique_qr_token(db),
    )
    db.add(department)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department code or grievance token already exists",
        ) from exc
    db.refresh(department)
    return department


def list_departments(db: Session) -> list[Department]:
    return list(db.scalars(select(Department).order_by(Department.name.asc())))


def get_department(db: Session, department_id: int) -> Department:
    department = db.get(Department, department_id)
    if department is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Department not found",
        )
    return department


def update_department(
    db: Session,
    department_id: int,
    payload: DepartmentUpdate,
) -> Department:
    department = get_department(db, department_id)
    changes = payload.model_dump(exclude_unset=True)

    if "code" in changes:
        ensure_code_available(db, changes["code"], department_id)

    for field, value in changes.items():
        setattr(department, field, value)

    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Department code or grievance token already exists",
        ) from exc
    db.refresh(department)
    return department
