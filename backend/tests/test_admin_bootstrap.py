import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import cli
from app.cli import create_first_admin
from app.db.database import Base
from app.models import Admin
from app.services.auth import verify_password


@pytest.fixture()
def admin_db():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_create_first_admin_normalizes_email_and_hashes_password(admin_db):
    admin_id = create_first_admin(
        admin_db,
        name="  Local Administrator  ",
        email="  ADMIN@example.com ",
        password="a-long-development-password",
        environment="development",
    )

    saved_admin = admin_db.scalar(select(Admin).where(Admin.id == admin_id))
    assert saved_admin is not None
    assert saved_admin.name == "Local Administrator"
    assert saved_admin.email == "admin@example.com"
    assert saved_admin.password_hash != "a-long-development-password"
    assert verify_password("a-long-development-password", saved_admin.password_hash)


def test_first_admin_provisioning_is_development_only(admin_db):
    with pytest.raises(RuntimeError, match="only in development"):
        create_first_admin(
            admin_db,
            name="Local Admin",
            email="admin@example.com",
            password="a-long-development-password",
            environment="production",
        )

    assert admin_db.scalar(select(Admin.id)) is None


def test_cli_refuses_production_before_prompting(monkeypatch, capsys):
    monkeypatch.setattr(cli.settings, "environment", "production")
    monkeypatch.setattr(
        "builtins.input",
        lambda *_: pytest.fail("Production command must not prompt for credentials."),
    )

    assert cli.main(["create-admin"]) == 1
    assert "only in development" in capsys.readouterr().err


def test_first_admin_provisioning_refuses_existing_admin(admin_db):
    create_first_admin(
        admin_db,
        name="First Admin",
        email="first@example.com",
        password="a-long-development-password",
        environment="development",
    )

    with pytest.raises(RuntimeError, match="An admin already exists"):
        create_first_admin(
            admin_db,
            name="Second Admin",
            email="second@example.com",
            password="another-development-password",
            environment="development",
        )

    assert len(admin_db.scalars(select(Admin)).all()) == 1


@pytest.mark.parametrize(
    ("name", "email", "password", "error"),
    [
        ("A", "admin@example.com", "a-long-development-password", "name"),
        ("Local Admin", "not-an-email", "a-long-development-password", "email"),
        ("Local Admin", "admin@example.com", "short", "12 characters"),
        ("Local Admin", "admin@example.com", "é" * 37, "72 UTF-8 bytes"),
    ],
)
def test_first_admin_provisioning_validates_input(
    admin_db, name, email, password, error
):
    with pytest.raises(ValueError, match=error):
        create_first_admin(
            admin_db,
            name=name,
            email=email,
            password=password,
            environment="development",
        )
