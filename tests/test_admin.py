import pytest

def test_admin_list_users(client, auth_user):
    """Verify administrator can list all registered users."""
    # Login as admin
    admin_res = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "Admin123!"
    })
    assert admin_res.status_code == 200
    admin_token = admin_res.get_json()["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    # Fetch users list
    res = client.get("/api/admin/users", headers=admin_headers)
    assert res.status_code == 200
    data = res.get_json()
    assert "users" in data
    assert data["count"] >= 2  # auth_user and admin

def test_non_admin_forbidden_from_admin_routes(client, auth_user):
    """Verify standard users cannot access administrator endpoints."""
    res = client.get("/api/admin/users", headers=auth_user["headers"])
    assert res.status_code == 403
    assert "Administrator privileges required" in res.get_json()["error"]

def test_admin_reject_and_reinstate_user(client, auth_user):
    """Verify administrator can reject a user ID, preventing them from logging in."""
    # Login as admin
    admin_res = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "Admin123!"
    })
    admin_token = admin_res.get_json()["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    target_user_id = auth_user["user_id"]

    # Reject user ID
    reject_res = client.put(f"/api/admin/users/{target_user_id}/status", json={"status": "rejected"}, headers=admin_headers)
    assert reject_res.status_code == 200
    assert reject_res.get_json()["user"]["status"] == "rejected"

    # User attempts to make an API request with existing token -> 403 Forbidden
    note_res = client.get("/api/notes", headers=auth_user["headers"])
    assert note_res.status_code == 403

    # User attempts to login again -> 403 Forbidden
    login_res = client.post("/api/auth/login", json={
        "username": auth_user["username"],
        "password": "Password123!"
    })
    assert login_res.status_code == 403
    assert "rejected" in login_res.get_json()["error"].lower()

    # Reinstate user ID
    activate_res = client.put(f"/api/admin/users/{target_user_id}/status", json={"status": "active"}, headers=admin_headers)
    assert activate_res.status_code == 200
    assert activate_res.get_json()["user"]["status"] == "active"

    # User can log in again successfully
    login_retry = client.post("/api/auth/login", json={
        "username": auth_user["username"],
        "password": "Password123!"
    })
    assert login_retry.status_code == 200

def test_admin_delete_user(client, auth_user):
    """Verify administrator can permanently delete a user ID."""
    admin_res = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "Admin123!"
    })
    admin_token = admin_res.get_json()["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    target_user_id = auth_user["user_id"]

    # Delete user
    del_res = client.delete(f"/api/admin/users/{target_user_id}", headers=admin_headers)
    assert del_res.status_code == 200

    # User should no longer exist
    login_res = client.post("/api/auth/login", json={
        "username": auth_user["username"],
        "password": "Password123!"
    })
    assert login_res.status_code == 401
