from __future__ import annotations

from fastapi.testclient import TestClient


def register(client: TestClient, email: str, password: str):
    return client.post("/api/auth/register", json={"email": email, "password": password})


def login(client: TestClient, email: str, password: str):
    return client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )


def test_register_and_login_flow(client: TestClient):
    resp = register(client, "user@example.com", "password123")
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "user@example.com"

    resp = login(client, "user@example.com", "password123")
    assert resp.status_code == 200
    tokens = resp.json()
    assert "access_token" in tokens and "refresh_token" in tokens


def test_refresh_token(client: TestClient):
    register(client, "user2@example.com", "password123")
    tokens = login(client, "user2@example.com", "password123").json()

    resp = client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert resp.status_code == 200
    new_tokens = resp.json()
    assert new_tokens["access_token"] and new_tokens["refresh_token"]


def test_change_password_success(client: TestClient):
    register(client, "user3@example.com", "password123")
    tokens = login(client, "user3@example.com", "password123").json()
    access = tokens["access_token"]

    resp = client.post(
        "/api/auth/change-password",
        json={"old_password": "password123", "new_password": "newpass456"},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert resp.status_code == 204

    resp = login(client, "user3@example.com", "newpass456")
    assert resp.status_code == 200


def test_change_password_wrong_old(client: TestClient):
    register(client, "user4@example.com", "password123")
    tokens = login(client, "user4@example.com", "password123").json()
    access = tokens["access_token"]

    resp = client.post(
        "/api/auth/change-password",
        json={"old_password": "wrong", "new_password": "newpass456"},
        headers={"Authorization": f"Bearer {access}"},
    )
    assert resp.status_code == 400


def test_forgot_and_reset_password_flow(client: TestClient):
    email = "user5@example.com"
    register(client, email, "password123")

    resp = client.post("/api/auth/forgot-password", json={"email": email})
    assert resp.status_code == 200
    token = resp.json().get("reset_token")
    assert token  # we expose token in dev for tests

    resp = client.post("/api/auth/reset-password", json={"token": token, "new_password": "newpass456"})
    assert resp.status_code == 200

    resp = login(client, email, "newpass456")
    assert resp.status_code == 200


