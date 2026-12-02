import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import Settings
from app.db.database import Base, get_db
from app.main import app


def test_production_environment_requires_strong_jwt_secret():
    with pytest.raises(ValidationError):
        Settings(environment="production", jwt_secret_key="change-me")

    settings = Settings(
        environment="production",
        jwt_secret_key="a" * 32,
        cors_origins="http://localhost:3000,http://127.0.0.1:3000",
    )
    assert settings.cors_origins == [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]


def test_admin_routes_reject_missing_authentication():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            for path in (
                "/admin/departments",
                "/admin/tickets",
            ):
                response = client.get(path)
                assert response.status_code == 401
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()


def test_public_tracking_never_returns_private_fields():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as client:
            response = client.post(
                "/public/tickets/track",
                json={"ticket_number": "GRV-20261202-FFFFFFFFFFFFFFFF"},
            )
            assert response.status_code == 404
            assert response.json() == {"detail": "Ticket not found"}
    finally:
        app.dependency_overrides.clear()
        Base.metadata.drop_all(engine)
        engine.dispose()
