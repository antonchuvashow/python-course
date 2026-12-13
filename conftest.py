"""Общие фикстуры и помощники для всех тестов (tests/ и examples/).

Тесты выполняются на изолированной БД SQLite в памяти (через aiosqlite),
поэтому PostgreSQL для прогона тестов не требуется.
"""
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import ROLE_ADMIN, User


@pytest_asyncio.fixture
async def session_factory():
    """Поднять чистую БД в памяти и вернуть фабрику сессий."""
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    await engine.dispose()


@pytest_asyncio.fixture
async def client(session_factory):
    """HTTP-клиент с подменённой зависимостью БД на тестовую сессию."""

    async def override_get_db():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        yield test_client
    app.dependency_overrides.clear()


# ---------- Вспомогательные функции ----------
async def register_user(client, login="user1", password="userpass"):
    """Зарегистрировать пользователя и вернуть его данные."""
    resp = await client.post(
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


async def login(client, login_value, password):
    """Выполнить вход и вернуть пару токенов."""
    resp = await client.post(
        "/auth/login", json={"login": login_value, "password": password}
    )
    assert resp.status_code == 200, resp.text
    return resp.json()


def auth_header(token):
    """Собрать заголовок авторизации."""
    return {"Authorization": f"Bearer {token}"}


async def create_category(client, headers, name="Электроника"):
    """Создать категорию от имени администратора."""
    resp = await client.post("/categories", json={"name": name}, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


async def create_product(client, headers, **overrides):
    """Создать товар от имени администратора."""
    payload = {
        "name": "Телефон",
        "description": "Хороший телефон",
        "price": "1000.00",
        "rating": "4.5",
    }
    payload.update(overrides)
    resp = await client.post("/products", json=payload, headers=headers)
    assert resp.status_code == 201, resp.text
    return resp.json()


# ---------- Фикстуры с готовой авторизацией ----------
@pytest_asyncio.fixture
async def user_headers(client):
    """Заголовки авторизации обычного пользователя."""
    await register_user(client, "user1", "userpass")
    tokens = await login(client, "user1", "userpass")
    return auth_header(tokens["access_token"])


@pytest_asyncio.fixture
async def admin_headers(client, session_factory):
    """Заголовки авторизации администратора (создаётся напрямую в БД)."""
    async with session_factory() as session:
        session.add(
            User(
                first_name="Admin",
                last_name="Root",
                login="admin",
                password_hash=hash_password("adminpass"),
                role=ROLE_ADMIN,
            )
        )
        await session.commit()
    tokens = await login(client, "admin", "adminpass")
    return auth_header(tokens["access_token"])
