from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.department import Department


def list_public_departments(db: Session) -> list[Department]:
    return list(db.scalars(select(Department).order_by(Department.name.asc())))
