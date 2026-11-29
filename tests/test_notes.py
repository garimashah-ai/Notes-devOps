import pytest

def test_create_and_read_note(client, auth_user):
    """Verify note creation and retrieval."""
    note_payload = {
        "title": "Kubernetes Ingress Architecture",
        "content": "Configure Nginx Ingress Controller with TLS termination and path routing.",
        "category": "Kubernetes",
        "color": "#6366f1",
        "is_pinned": True
    }
    # Create note
    res = client.post("/api/notes", json=note_payload, headers=auth_user["headers"])
    assert res.status_code == 201
    created = res.get_json()["note"]
    assert created["title"] == note_payload["title"]
    assert created["is_pinned"] is True
    note_id = created["id"]

    # Read single note
    res_single = client.get(f"/api/notes/{note_id}", headers=auth_user["headers"])
    assert res_single.status_code == 200
    assert res_single.get_json()["note"]["id"] == note_id

    # List notes
    res_list = client.get("/api/notes", headers=auth_user["headers"])
    assert res_list.status_code == 200
    notes = res_list.get_json()["notes"]
    assert len(notes) == 1
    assert notes[0]["id"] == note_id

def test_update_note(client, auth_user):
    """Verify updating title, content, category, and pinned status."""
    res = client.post("/api/notes", json={"title": "Original Title", "content": "Body"}, headers=auth_user["headers"])
    note_id = res.get_json()["note"]["id"]

    update_payload = {
        "title": "Updated Title",
        "content": "Updated body content.",
        "category": "DevOps",
        "is_pinned": True,
        "is_archived": False
    }
    res_put = client.put(f"/api/notes/{note_id}", json=update_payload, headers=auth_user["headers"])
    assert res_put.status_code == 200
    updated = res_put.get_json()["note"]
    assert updated["title"] == "Updated Title"
    assert updated["category"] == "DevOps"
    assert updated["is_pinned"] is True

def test_delete_note(client, auth_user):
    """Verify note deletion and subsequent 404."""
    res = client.post("/api/notes", json={"title": "To Delete", "content": "Will be removed"}, headers=auth_user["headers"])
    note_id = res.get_json()["note"]["id"]

    res_del = client.delete(f"/api/notes/{note_id}", headers=auth_user["headers"])
    assert res_del.status_code == 200

    # Ensure deleted
    res_get = client.get(f"/api/notes/{note_id}", headers=auth_user["headers"])
    assert res_get.status_code == 404

def test_user_note_isolation(client, auth_user, second_user):
    """Verify users cannot view, edit, or delete each other's notes."""
    # User 1 creates note
    res = client.post("/api/notes", json={"title": "User 1 Secret Note", "content": "Confidential"}, headers=auth_user["headers"])
    user1_note_id = res.get_json()["note"]["id"]

    # User 2 tries to access User 1's note
    res_get = client.get(f"/api/notes/{user1_note_id}", headers=second_user["headers"])
    assert res_get.status_code == 404

    # User 2 tries to edit User 1's note
    res_put = client.put(f"/api/notes/{user1_note_id}", json={"title": "Hacked Title"}, headers=second_user["headers"])
    assert res_put.status_code == 404

    # User 2 tries to delete User 1's note
    res_del = client.delete(f"/api/notes/{user1_note_id}", headers=second_user["headers"])
    assert res_del.status_code == 404

    # User 2 listing notes should not see User 1's note
    res_list = client.get("/api/notes", headers=second_user["headers"])
    assert res_list.get_json()["count"] == 0

def test_search_and_category_filtering(client, auth_user):
    """Verify search filter and category chip filtering."""
    client.post("/api/notes", json={"title": "Terraform AWS Modules", "content": "VPC and EC2 modules", "category": "IaC"}, headers=auth_user["headers"])
    client.post("/api/notes", json={"title": "Ansible Playbook", "content": "Docker and K8s configuration", "category": "Automation"}, headers=auth_user["headers"])
    client.post("/api/notes", json={"title": "Docker Compose", "content": "Multi-container setup", "category": "Containers"}, headers=auth_user["headers"])

    # Search for Terraform
    res_search = client.get("/api/notes?search=Terraform", headers=auth_user["headers"])
    assert res_search.get_json()["count"] == 1
    assert "Terraform" in res_search.get_json()["notes"][0]["title"]

    # Filter by category "Containers"
    res_cat = client.get("/api/notes?category=Containers", headers=auth_user["headers"])
    assert res_cat.get_json()["count"] == 1
    assert res_cat.get_json()["notes"][0]["category"] == "Containers"

def test_categories_and_stats_endpoints(client, auth_user):
    """Verify /api/notes/categories and /api/notes/stats endpoints."""
    client.post("/api/notes", json={"title": "Note A", "content": "A", "category": "Work", "is_pinned": True}, headers=auth_user["headers"])
    client.post("/api/notes", json={"title": "Note B", "content": "B", "category": "Personal"}, headers=auth_user["headers"])

    res_cat = client.get("/api/notes/categories", headers=auth_user["headers"])
    assert res_cat.status_code == 200
    categories = res_cat.get_json()["categories"]
    assert "Work" in categories
    assert "Personal" in categories

    res_stats = client.get("/api/notes/stats", headers=auth_user["headers"])
    assert res_stats.status_code == 200
    stats = res_stats.get_json()["stats"]
    assert stats["total_notes"] == 2
    assert stats["pinned_notes"] == 1
    assert stats["categories_count"] == 2
