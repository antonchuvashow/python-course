"""Тесты сервиса регистрации, аутентификации и токенов."""
from conftest import auth_header, login, register_user


async def test_register_success(client):
    data = await register_user(client, "newuser", "secret1")
    assert data["login"] == "newuser"
    assert data["role"] == "user"
    assert "password" not in data


async def test_register_duplicate_login(client):
    await register_user(client, "dup", "secret1")
    resp = await client.post(
        "/auth/register",
        json={
            "first_name": "A",
            "last_name": "B",
            "login": "dup",
            "password": "secret1",
        },
    )
    assert resp.status_code == 409


async def test_register_validation_error(client):
    # Слишком короткий пароль - ожидаем 422 от Pydantic.
    resp = await client.post(
        "/auth/register",
        json={
            "first_name": "A",
            "last_name": "B",
            "login": "shortpw",
            "password": "123",
        },
    )
    assert resp.status_code == 422


async def test_login_success(client):
    await register_user(client, "loginuser", "secret1")
    tokens = await login(client, "loginuser", "secret1")
    assert tokens["access_token"]
    assert tokens["refresh_token"]
    assert tokens["token_type"] == "bearer"


async def test_login_wrong_password(client):
    await register_user(client, "wrongpass", "secret1")
    resp = await client.post(
        "/auth/login", json={"login": "wrongpass", "password": "bad"}
    )
    assert resp.status_code == 401


async def test_me_requires_auth(client):
    resp = await client.get("/auth/me")
    assert resp.status_code == 401


async def test_me_with_token(client, user_headers):
    resp = await client.get("/auth/me", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["login"] == "user1"


async def test_change_password(client):
    await register_user(client, "chpass", "oldpass1")
    tokens = await login(client, "chpass", "oldpass1")
    headers = auth_header(tokens["access_token"])

    resp = await client.post(
        "/auth/change-password",
        json={"old_password": "oldpass1", "new_password": "newpass1"},
        headers=headers,
    )
    assert resp.status_code == 204

    old = await client.post(
        "/auth/login", json={"login": "chpass", "password": "oldpass1"}
    )
    assert old.status_code == 401
    new = await client.post(
        "/auth/login", json={"login": "chpass", "password": "newpass1"}
    )
    assert new.status_code == 200


async def test_change_password_wrong_old(client, user_headers):
    resp = await client.post(
        "/auth/change-password",
        json={"old_password": "incorrect", "new_password": "newpass1"},
        headers=user_headers,
    )
    assert resp.status_code == 400


async def test_refresh_token(client):
    await register_user(client, "refuser", "secret1")
    tokens = await login(client, "refuser", "secret1")
    resp = await client.post(
        "/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert resp.status_code == 200
    assert resp.json()["access_token"]


async def test_refresh_with_access_token_rejected(client):
    await register_user(client, "refuser2", "secret1")
    tokens = await login(client, "refuser2", "secret1")
    resp = await client.post(
        "/auth/refresh", json={"refresh_token": tokens["access_token"]}
    )
    assert resp.status_code == 401
