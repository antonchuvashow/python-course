from tests.conftest import auth_header, login, register_user


def test_register_success(client):
    data = register_user(client, "newuser", "secret1")
    assert data["login"] == "newuser"
    assert data["role"] == "user"
    assert "password" not in data


def test_register_duplicate_login(client):
    register_user(client, "dup", "secret1")
    resp = client.post(
        "/auth/register",
        json={
            "first_name": "A",
            "last_name": "B",
            "login": "dup",
            "password": "secret1",
        },
    )
    assert resp.status_code == 409


def test_login_success(client):
    register_user(client, "loginuser", "secret1")
    tokens = login(client, "loginuser", "secret1")
    assert tokens["access_token"]
    assert tokens["refresh_token"]
    assert tokens["token_type"] == "bearer"


def test_login_wrong_password(client):
    register_user(client, "wrongpass", "secret1")
    resp = client.post(
        "/auth/login", json={"login": "wrongpass", "password": "bad"}
    )
    assert resp.status_code == 401


def test_me_requires_auth(client):
    assert client.get("/auth/me").status_code == 401


def test_me_with_token(client, user_headers):
    resp = client.get("/auth/me", headers=user_headers)
    assert resp.status_code == 200
    assert resp.json()["login"] == "user1"


def test_change_password(client):
    register_user(client, "chpass", "oldpass1")
    tokens = login(client, "chpass", "oldpass1")
    headers = auth_header(tokens["access_token"])

    resp = client.post(
        "/auth/change-password",
        json={"old_password": "oldpass1", "new_password": "newpass1"},
        headers=headers,
    )
    assert resp.status_code == 204

    assert client.post(
        "/auth/login", json={"login": "chpass", "password": "oldpass1"}
    ).status_code == 401
    assert client.post(
        "/auth/login", json={"login": "chpass", "password": "newpass1"}
    ).status_code == 200


def test_change_password_wrong_old(client, user_headers):
    resp = client.post(
        "/auth/change-password",
        json={"old_password": "incorrect", "new_password": "newpass1"},
        headers=user_headers,
    )
    assert resp.status_code == 400


def test_refresh_token(client):
    register_user(client, "refuser", "secret1")
    tokens = login(client, "refuser", "secret1")
    resp = client.post(
        "/auth/refresh", json={"refresh_token": tokens["refresh_token"]}
    )
    assert resp.status_code == 200
    assert resp.json()["access_token"]


def test_refresh_with_access_token_rejected(client):
    register_user(client, "refuser2", "secret1")
    tokens = login(client, "refuser2", "secret1")
    resp = client.post(
        "/auth/refresh", json={"refresh_token": tokens["access_token"]}
    )
    assert resp.status_code == 401
