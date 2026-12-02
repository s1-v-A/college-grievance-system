import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.auth import get_current_admin
from app.db.database import Base, get_db
from app.main import app
from app.models import Admin, Department


@pytest.fixture()
def department_client():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)

    with Session(engine) as db:
        admin = Admin(
            name="Department Admin",
            email="department-admin@example.com",
            password_hash="unused-test-hash",
        )
        db.add(admin)
        db.commit()
        admin_id = admin.id

    def override_get_db():
        with Session(engine) as db:
            yield db

    def override_get_admin():
        with Session(engine) as db:
            return db.get(Admin, admin_id)

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_admin] = override_get_admin

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_create_department_generates_unique_public_url(department_client):
    response = department_client.post(
        "/admin/departments",
        json={
            "name": "Information Technology",
            "code": "it",
            "description": "Technology support",
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Information Technology"
    assert body["code"] == "IT"
    assert body["qr_token"]
    assert body["grievance_url"].endswith(f"/grievance/{body['qr_token']}")

    second = department_client.post(
        "/admin/departments",
        json={"name": "Examinations", "code": "EXAM"},
    )
    assert second.status_code == 201
    assert second.json()["qr_token"] != body["qr_token"]


def test_department_crud_and_update(department_client):
    created = department_client.post(
        "/admin/departments",
        json={"name": "Academic Office", "code": "ACA"},
    )
    assert created.status_code == 201
    department_id = created.json()["id"]

    listed = department_client.get("/admin/departments")
    assert listed.status_code == 200
    assert listed.json()[0]["code"] == "ACA"

    details = department_client.get(f"/admin/departments/{department_id}")
    assert details.status_code == 200
    assert details.json()["name"] == "Academic Office"

    updated = department_client.patch(
        f"/admin/departments/{department_id}",
        json={"name": "Student Academic Office", "description": "Academic support"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Student Academic Office"
    assert updated.json()["description"] == "Academic support"


def test_duplicate_department_code_is_rejected(department_client):
    first = department_client.post(
        "/admin/departments",
        json={"name": "Library", "code": "LIB"},
    )
    assert first.status_code == 201

    duplicate = department_client.post(
        "/admin/departments",
        json={"name": "Library Services", "code": "lib"},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"] == "A department with this code already exists"


def test_update_duplicate_code_is_rejected(department_client):
    first = department_client.post(
        "/admin/departments",
        json={"name": "Library", "code": "LIB"},
    )
    second = department_client.post(
        "/admin/departments",
        json={"name": "Hostel", "code": "HOSTEL"},
    )
    assert first.status_code == 201
    assert second.status_code == 201

    duplicate = department_client.patch(
        f"/admin/departments/{second.json()['id']}",
        json={"code": "lib"},
    )
    assert duplicate.status_code == 409


def test_department_input_validation(department_client):
    invalid_code = department_client.post(
        "/admin/departments",
        json={"name": "Finance", "code": "bad code"},
    )
    assert invalid_code.status_code == 422

    empty_update = department_client.patch(
        "/admin/departments/1",
        json={},
    )
    assert empty_update.status_code == 422


def test_department_routes_require_authentication(department_client):
    app.dependency_overrides.pop(get_current_admin)
    try:
        response = department_client.get("/admin/departments")
        assert response.status_code == 401
    finally:
        app.dependency_overrides[get_current_admin] = lambda: None
