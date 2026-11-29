import pytest

def test_user_registration_success(client):
    """Verify new user registration with valid credentials."""
    payload = {
        "username": "devops_hero",
        "email": "devops@example.com",
        "password": "StrongPassword123!"
    }
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 201
    data = res.get_json()
    assert "token" in data
    assert data["user"]["username"] == "devops_hero"
    assert data["user"]["email"] == "devops@example.com"

def test_user_registration_validation_errors(client):
    """Verify rejection of short usernames, invalid emails, and weak passwords."""
    # Short username
    res = client.post("/api/auth/register", json={
        "username": "ab",
        "email": "test@test.com",
        "password": "password123"
    })
    assert res.status_code == 400
    assert "details" in res.get_json()

    # Invalid email
    res = client.post("/api/auth/register", json={
        "username": "valid_user",
        "email": "not-an-email",
        "password": "password123"
    })
    assert res.status_code == 400

    # Short password
    res = client.post("/api/auth/register", json={
        "username": "valid_user",
        "email": "valid@test.com",
        "password": "123"
    })
    assert res.status_code == 400

def test_duplicate_user_registration(client, auth_user):
    """Verify duplicate username or email returns 409 Conflict."""
    res = client.post("/api/auth/register", json={
        "username": auth_user["username"],
        "email": "different@test.com",
        "password": "Password123!"
    })
    assert res.status_code == 409

    res = client.post("/api/auth/register", json={
        "username": "unique_username",
        "email": auth_user["email"],
        "password": "Password123!"
    })
    assert res.status_code == 409

def test_user_login_success(client, auth_user):
    """Verify user can authenticate via username or email."""
    # Via username
    res = client.post("/api/auth/login", json={
        "username": auth_user["username"],
        "password": "Password123!"
    })
    assert res.status_code == 200
    assert "token" in res.get_json()

    # Via email
    res = client.post("/api/auth/login", json={
        "email": auth_user["email"],
        "password": "Password123!"
    })
    assert res.status_code == 200

def test_user_login_invalid_credentials(client, auth_user):
    """Verify login fails with wrong password."""
    res = client.post("/api/auth/login", json={
        "username": auth_user["username"],
        "password": "WrongPassword!"
    })
    assert res.status_code == 401

def test_get_current_user_profile(client, auth_user):
    """Verify /api/auth/me returns current user info."""
    res = client.get("/api/auth/me", headers=auth_user["headers"])
    assert res.status_code == 200
    data = res.get_json()
    assert data["user"]["username"] == auth_user["username"]
    assert data["user"]["email"] == auth_user["email"]

def test_missing_or_invalid_auth_token(client):
    """Verify protected route rejects missing or malformed token."""
    # Missing token
    res = client.get("/api/auth/me")
    assert res.status_code == 401

    # Malformed token
    res = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.value"})
    assert res.status_code == 401
