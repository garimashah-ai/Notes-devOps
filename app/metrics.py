from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from flask import Response

# Prometheus Metrics Definitions
HTTP_REQUESTS_TOTAL = Counter(
    "notes_http_requests_total",
    "Total number of HTTP requests processed by endpoint and status code",
    ["method", "endpoint", "status"]
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "notes_http_request_duration_seconds",
    "HTTP request latency histogram in seconds",
    ["endpoint"],
    buckets=[0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0]
)

TOTAL_NOTES_GAUGE = Gauge(
    "notes_total_count",
    "Total number of notes stored in the database"
)

TOTAL_USERS_GAUGE = Gauge(
    "notes_total_users_count",
    "Total number of registered users in the database"
)

ACTIVE_SESSIONS_GAUGE = Gauge(
    "notes_active_logins_total",
    "Count of recent user logins tracked"
)

def update_database_gauges():
    """Update database-level Prometheus metrics."""
    try:
        from app.database import db_session
        from app.models import Note, User
        if db_session:
            total_notes = db_session.query(Note).count()
            total_users = db_session.query(User).count()
            TOTAL_NOTES_GAUGE.set(total_notes)
            TOTAL_USERS_GAUGE.set(total_users)
    except Exception:
        pass

def get_metrics_response():
    """Export all metrics for Prometheus scraping."""
    update_database_gauges()
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
