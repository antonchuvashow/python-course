import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import ROLE_ADMIN, User
from app.security import hash_password


@pytest.fixture
def session_factory():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(session_factory):
    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def register_user(client, login="user1", password="userpass"):
    resp = client.post(
        "/auth/register",
        json={
            "first_name": "Test",
            "last_name": "User",
            "login": login,
            "password": password,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def login(client, login_value, password):
    resp = client.post(
        "/auth/login", json={"login": login_value, "password": password}
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    register_user(client, "user1", "userpass")
    tokens = login(client, "user1", "userpass")
    return auth_header(tokens["access_token"])


@pytest.fixture
def admin_headers(client, session_factory):
    db = session_factory()
    db.add(
        User(
            first_name="Admin",
            last_name="Root",
            login="admin",
            password_hash=hash_password("adminpass"),
            role=ROLE_ADMIN,
        )
    )
    db.commit()
    db.close()
    tokens = login(client, "admin", "adminpass")
    return auth_header(tokens["access_token"])


def create_category(client, admin_headers, name="Электроника"):
    resp = client.post("/categories", json={"name": name}, headers=admin_headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


def create_product(client, admin_headers, **overrides):
    payload = {
        "name": "Телефон",
        "description": "Хороший телефон",
        "price": "1000.00",
        "rating": "4.5",
    }
    payload.update(overrides)
    resp = client.post("/products", json=payload, headers=admin_headers)
    assert resp.status_code == 201, resp.text
    return resp.json()
