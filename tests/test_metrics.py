import pytest

def test_health_check_endpoint(client):
    """Verify /health endpoint returns 200 OK and JSON status."""
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["database"] == "healthy"
    assert "version" in data
    assert "timestamp" in data

def test_prometheus_metrics_endpoint(client, auth_user):
    """Verify /metrics exports Prometheus text format with expected metrics."""
    # Trigger requests to increment metrics
    client.get("/health")
    client.get("/api/notes", headers=auth_user["headers"])

    res = client.get("/metrics")
    assert res.status_code == 200
    assert "text/plain" in res.content_type
    content = res.get_data(as_text=True)

    # Check Prometheus metric names exist
    assert "notes_http_requests_total" in content
    assert "notes_http_request_duration_seconds" in content
    assert "notes_total_count" in content
    assert "notes_total_users_count" in content

def test_frontend_index_route(client):
    """Verify root / serves HTML single-page application."""
    res = client.get("/")
    assert res.status_code == 200
    assert "text/html" in res.content_type
    html = res.get_data(as_text=True)
    assert "CloudNotes" in html
    assert "DevOps Capstone Project" in html
