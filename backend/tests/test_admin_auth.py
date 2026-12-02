import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.main import app
from app.models import Admin
from app.services.auth import hash_password, verify_password


@pytest.fixture()
def auth_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        db.add(
            Admin(
                name="Test Admin",
                email="admin@example.com",
                password_hash=hash_password("correct-password"),
            )
        )
        db.commit()

    def override_get_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_hash_password_and_verify():
    password_hash = hash_password("secure-password")

    assert password_hash != "secure-password"
    assert verify_password("secure-password", password_hash)
    assert not verify_password("wrong-password", password_hash)
    assert not verify_password("secure-password", "invalid-hash")


def test_admin_login(auth_client):
    response = auth_client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "correct-password"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_admin_login_rejects_invalid_password(auth_client):
    response = auth_client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"
    assert response.headers["www-authenticate"] == "Bearer"


def test_admin_login_normalizes_email_case(auth_client):
    response = auth_client.post(
        "/auth/login",
        json={"email": "ADMIN@EXAMPLE.COM", "password": "correct-password"},
    )

    assert response.status_code == 200


def test_admin_profile_requires_valid_token(auth_client):
    missing = auth_client.get("/auth/me")
    assert missing.status_code == 401

    invalid = auth_client.get(
        "/auth/me",
        headers={"Authorization": "Bearer not-a-valid-token"},
    )
    assert invalid.status_code == 401

    login = auth_client.post(
        "/auth/login",
        json={"email": "admin@example.com", "password": "correct-password"},
    )
    token = login.json()["access_token"]

    valid = auth_client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert valid.status_code == 200
    assert valid.json() == {
        "id": 1,
        "name": "Test Admin",
        "email": "admin@example.com",
    }
