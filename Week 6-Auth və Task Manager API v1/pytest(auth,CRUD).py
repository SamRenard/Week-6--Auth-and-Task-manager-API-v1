
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db


# Fixtures

@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose()


@pytest.fixture
def client(db_session):
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


# Helper functions

def register_user(
    client,
    email="user@example.com",
    password="StrongPass123!",
):
    return client.post(
        "/auth/register",
        json={
            "email": email,
            "password": password,
        },
    )


def login_user(
    client,
    email="user@example.com",
    password="StrongPass123!",
):
    response = client.post(
        "/auth/login",
        data={
            "username": email,
            "password": password,
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_task(client, headers, title="Test Task"):
    return client.post(
        "/tasks/",
        headers=headers,
        json={
            "title": title,
            "description": "Test description",
        },
    )


# Authentication Tests

def test_register_success(client):
    response = register_user(client)
    assert response.status_code in (200, 201)


def test_register_duplicate_email(client):
    register_user(client)
    response = register_user(client)
    assert response.status_code == 409


def test_register_invalid_email(client):
    response = register_user(client, email="invalid-email")
    assert response.status_code == 422


def test_register_missing_password(client):
    response = client.post(
        "/auth/register",
        json={"email": "user@example.com"},
    )
    assert response.status_code == 422


def test_login_success(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        data={
            "username": "user@example.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_login_wrong_password(client):
    register_user(client)

    response = client.post(
        "/auth/login",
        data={
            "username": "user@example.com",
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post(
        "/auth/login",
        data={
            "username": "unknown@example.com",
            "password": "StrongPass123!",
        },
    )

    assert response.status_code == 401


# Authorization Tests

def test_protected_endpoint_without_token(client):
    response = client.get("/tasks/")
    assert response.status_code == 401


def test_protected_endpoint_invalid_token(client):
    response = client.get(
        "/tasks/",
        headers={
            "Authorization": "Bearer invalid.token.value"
        },
    )

    assert response.status_code == 401


# CRUD Tests

def test_create_task_success(client):
    register_user(client)
    headers = login_user(client)

    response = create_task(client, headers)

    assert response.status_code in (200, 201)
    assert response.json()["title"] == "Test Task"


def test_create_task_without_token(client):
    response = create_task(client, headers={})
    assert response.status_code == 401


def test_get_all_tasks(client):
    register_user(client)
    headers = login_user(client)

    create_task(client, headers)

    response = client.get("/tasks/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) >= 1


def test_get_task_by_id(client):
    register_user(client)
    headers = login_user(client)

    created = create_task(client, headers)
    task_id = created.json()["id"]

    response = client.get(
        f"/tasks/{task_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == task_id


def test_get_nonexistent_task(client):
    register_user(client)
    headers = login_user(client)

    response = client.get(
        "/tasks/99999",
        headers=headers,
    )

    assert response.status_code == 404


def test_update_task(client):
    register_user(client)
    headers = login_user(client)

    created = create_task(client, headers)
    task_id = created.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        headers=headers,
        json={
            "title": "Updated Task",
            "description": "Updated description",
        },
    )

    assert response.status_code == 200


def test_update_nonexistent_task(client):
    register_user(client)
    headers = login_user(client)

    response = client.put(
        "/tasks/99999",
        headers=headers,
        json={
            "title": "Updated Task",
            "description": "Updated description",
        },
    )

    assert response.status_code == 404


def test_delete_task(client):
    register_user(client)
    headers = login_user(client)

    created = create_task(client, headers)
    task_id = created.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=headers,
    )

    assert response.status_code in (200, 204)


def test_delete_nonexistent_task(client):
    register_user(client)
    headers = login_user(client)

    response = client.delete(
        "/tasks/99999",
        headers=headers,
    )

    assert response.status_code == 404


# User Permission Tests

def test_user_cannot_access_another_users_task(client):
    register_user(client, email="first@example.com")
    first_headers = login_user(
        client,
        email="first@example.com",
    )

    created = create_task(client, first_headers)
    task_id = created.json()["id"]

    register_user(client, email="second@example.com")
    second_headers = login_user(
        client,
        email="second@example.com",
    )

    response = client.get(
        f"/tasks/{task_id}",
        headers=second_headers,
    )

    assert response.status_code == 404


def test_users_only_see_their_own_tasks(client):
    register_user(client, email="first@example.com")
    first_headers = login_user(
        client,
        email="first@example.com",
    )

    create_task(client, first_headers, "First User Task")

    register_user(client, email="second@example.com")
    second_headers = login_user(
        client,
        email="second@example.com",
    )

    create_task(client, second_headers, "Second User Task")

    response = client.get(
        "/tasks/",
        headers=first_headers,
    )

    assert response.status_code == 200

    titles = [task["title"] for task in response.json()]

    assert "First User Task" in titles
    assert "Second User Task" not in titles
