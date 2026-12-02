import argparse
import getpass
import sys

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import SessionLocal
from app.models import Admin
from app.services.auth import hash_password


def create_first_admin(
    db: Session,
    *,
    name: str,
    email: str,
    password: str,
    environment: str,
) -> int:
    if environment.strip().lower() != "development":
        raise RuntimeError("First-admin provisioning is available only in development.")

    name = name.strip()
    if not 2 <= len(name) <= 255:
        raise ValueError("Admin name must be between 2 and 255 characters.")

    try:
        email = str(TypeAdapter(EmailStr).validate_python(email.strip())).lower()
    except ValidationError as exc:
        raise ValueError("Enter a valid admin email address.") from exc

    if len(password) < 12:
        raise ValueError("Admin password must contain at least 12 characters.")
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Admin password must be no more than 72 UTF-8 bytes.")

    password_hash = hash_password(password)
    with db.begin():
        if db.bind is not None and db.bind.dialect.name == "postgresql":
            db.execute(text("SELECT pg_advisory_xact_lock(20261202)"))
        existing_admin = db.scalar(select(Admin.id).limit(1))
        if existing_admin is not None:
            raise RuntimeError(
                "An admin already exists; first-admin provisioning is only for an empty admin table."
            )

        admin = Admin(name=name, email=email, password_hash=password_hash)
        db.add(admin)
        db.flush()
        admin_id = admin.id
    return admin_id


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local development administration commands")
    parser.add_argument("command", choices=["create-admin"])
    args = parser.parse_args(argv)

    if settings.environment.strip().lower() != "development":
        print("First-admin provisioning is available only in development.", file=sys.stderr)
        return 1

    name = input("Admin name: ").strip()
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password (12+ characters): ")
    confirmation = getpass.getpass("Confirm admin password: ")
    if password != confirmation:
        print("Passwords do not match.", file=sys.stderr)
        return 1

    try:
        with SessionLocal() as db:
            create_first_admin(
                db,
                name=name,
                email=email,
                password=password,
                environment=settings.environment,
            )
    except (RuntimeError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    print("Development admin account created.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
