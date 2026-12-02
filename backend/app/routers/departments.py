from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.auth import get_current_admin
from app.db.database import get_db
from app.schemas.department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate,
)
from app.services.department import (
    create_department,
    department_response,
    get_department,
    list_departments,
    update_department,
)

router = APIRouter(prefix="/admin/departments", tags=["departments"])


@router.post(
    "",
    response_model=DepartmentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create(
    payload: DepartmentCreate,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    department = create_department(db, payload)
    return department_response(department)


@router.get("", response_model=list[DepartmentResponse])
def list_all(
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    return [department_response(department) for department in list_departments(db)]


@router.get("/{department_id}", response_model=DepartmentResponse)
def get(
    department_id: int,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    department = get_department(db, department_id)
    return department_response(department)


@router.patch("/{department_id}", response_model=DepartmentResponse)
def update(
    department_id: int,
    payload: DepartmentUpdate,
    db: Session = Depends(get_db),
    _: object = Depends(get_current_admin),
):
    department = update_department(db, department_id, payload)
    return department_response(department)
