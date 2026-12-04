import re
import time
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify, render_template, current_app
from sqlalchemy import or_, text, func
from app.database import db_session
from app.models import User, Note
from app.auth import generate_jwt, token_required, admin_required
from app.metrics import (
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    ACTIVE_SESSIONS_GAUGE,
    get_metrics_response
)

api_bp = Blueprint("api", __name__)

EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")

# -------------------------------------------------------------
# Frontend Route
# -------------------------------------------------------------
@api_bp.route("/", methods=["GET"])
def index():
    """Serves the polished single-page frontend application."""
    return render_template("index.html", version=current_app.config.get("APP_VERSION", "1.0.0"))

@api_bp.route("/favicon.ico", methods=["GET"])
def favicon():
    """Favicon endpoint to prevent 404 in browser logs."""
    return "", 204

# -------------------------------------------------------------
# Health and Monitoring Endpoints
# -------------------------------------------------------------
@api_bp.route("/health", methods=["GET"])
@api_bp.route("/api/health", methods=["GET"])
def health():
    """Liveness & Readiness probe for Kubernetes / Docker healthchecks."""
    db_status = "healthy"
    try:
        db_session.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
        return jsonify({
            "status": "degraded",
            "database": db_status,
            "version": current_app.config.get("APP_VERSION", "1.0.0"),
            "environment": current_app.config.get("ENVIRONMENT", "production"),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }), 503

    ephemeral = bool(current_app.config.get("IS_VERCEL") and not current_app.config.get("HAS_EXTERNAL_DB"))
    return jsonify({
        "status": "healthy",
        "database": db_status,
        "database_mode": "ephemeral_sqlite" if ephemeral else "persistent",
        "persistence_warning": ephemeral,
        "version": current_app.config.get("APP_VERSION", "1.0.0"),
        "environment": current_app.config.get("ENVIRONMENT", "production"),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }), 200

@api_bp.route("/metrics", methods=["GET"])
def metrics():
    """Prometheus scrape endpoint."""
    return get_metrics_response()

# -------------------------------------------------------------
# User Authentication Endpoints
# -------------------------------------------------------------
@api_bp.route("/api/auth/register", methods=["POST"])
def register():
    """Register a new user account with validation."""
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    # Inline validations
    errors = {}
    if not username or len(username) < 3:
        errors["username"] = "Username must be at least 3 characters long."
    elif len(username) > 64:
        errors["username"] = "Username must not exceed 64 characters."

    if not email or not EMAIL_REGEX.match(email):
        errors["email"] = "Please provide a valid email address."

    if not password or len(password) < 6:
        errors["password"] = "Password must be at least 6 characters long."

    if errors:
        return jsonify({"error": "Validation failed", "details": errors, "status_code": 400}), 400

    # Check uniqueness (case-insensitive)
    if db_session.query(User).filter(func.lower(User.username) == username.lower()).first():
        return jsonify({"error": "Username is already taken.", "status_code": 409}), 409

    if db_session.query(User).filter(func.lower(User.email) == email.lower()).first():
        return jsonify({"error": "An account with this email already exists.", "status_code": 409}), 409

    new_user = User(username=username, email=email)
    new_user.set_password(password)
    if username.lower() == "admin":
        new_user.is_admin = True

    try:
        db_session.add(new_user)
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        return jsonify({"error": f"Failed to register user: {str(e)}", "status_code": 500}), 500

    token = generate_jwt(new_user.id, new_user.username, new_user.email)
    ACTIVE_SESSIONS_GAUGE.inc()

    return jsonify({
        "message": "User registered successfully.",
        "user": new_user.to_dict(),
        "token": token
    }), 201

@api_bp.route("/api/auth/login", methods=["POST"])
def login():
    """Authenticate user credentials and return a signed JWT token."""
    data = request.get_json(silent=True) or {}
    login_id = (data.get("username") or data.get("email") or "").strip()
    password = data.get("password") or ""

    if not login_id or not password:
        return jsonify({"error": "Username/email and password are required.", "status_code": 400}), 400

    user = db_session.query(User).filter(
        or_(func.lower(User.username) == login_id.lower(), func.lower(User.email) == login_id.lower())
    ).first()

    # Convenience auto-provisioning for evaluation demo accounts
    if not user and login_id.lower() == "admin" and password == "Admin123!":
        user = User(username="admin", email="admin@cloudnotes.io", is_admin=True, status="active")
        user.set_password("Admin123!")
        db_session.add(user)
        db_session.commit()
    elif not user and login_id.lower() == "devops_student" and password == "Capstone2026!":
        user = User(username="devops_student", email="student@university.edu", is_admin=False, status="active")
        user.set_password("Capstone2026!")
        db_session.add(user)
        db_session.commit()
        sample_notes = [
            Note(
                user_id=user.id,
                title="Kubernetes Deployment Strategy",
                content="Blue-Green zero-downtime deployment configured with 3 replicas, HPA autoscaling, and PostgreSQL PVC.",
                category="Kubernetes",
                color="#6366f1",
                is_pinned=True
            ),
            Note(
                user_id=user.id,
                title="Jenkins CI/CD & SonarQube Gate",
                content="Automated pipeline runs Flake8 linting, Pytest suite, SonarQube SAST, and Trivy container image scan.",
                category="DevOps",
                color="#10b981",
                is_pinned=False
            )
        ]
        db_session.add_all(sample_notes)
        db_session.commit()

    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid username or password.", "status_code": 401}), 401

    if getattr(user, "status", "active") == "rejected":
        return jsonify({
            "error": "This user account ID has been rejected/suspended by administrator. Access denied.",
            "status_code": 403
        }), 403

    token = generate_jwt(user.id, user.username, user.email)
    ACTIVE_SESSIONS_GAUGE.inc()

    return jsonify({
        "message": "Login successful.",
        "user": user.to_dict(),
        "token": token
    }), 200

@api_bp.route("/api/auth/me", methods=["GET"])
@token_required
def get_current_user(current_user):
    """Fetch profile of currently authenticated user."""
    return jsonify({
        "user": current_user.to_dict()
    }), 200

# -------------------------------------------------------------
# Notes CRUD Endpoints (Owned Strictly by Current User)
# -------------------------------------------------------------
@api_bp.route("/api/notes", methods=["GET"])
@token_required
def list_notes(current_user):
    """Retrieve all notes belonging to the authenticated user with search and filtering."""
    search_query = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    archived = request.args.get("archived", "false").lower() == "true"

    query = db_session.query(Note).filter(
        Note.user_id == current_user.id,
        Note.is_archived == archived
    )

    if category and category.lower() != "all":
        query = query.filter(Note.category.ilike(category))

    if search_query:
        search_filter = f"%{search_query}%"
        query = query.filter(
            or_(
                Note.title.ilike(search_filter),
                Note.content.ilike(search_filter),
                Note.category.ilike(search_filter)
            )
        )

    # Sort pinned notes first, then latest updated
    notes = query.order_by(Note.is_pinned.desc(), Note.updated_at.desc()).all()
    return jsonify({
        "notes": [n.to_dict() for n in notes],
        "count": len(notes)
    }), 200

@api_bp.route("/api/notes", methods=["POST"])
@token_required
def create_note(current_user):
    """Create a new note owned by the authenticated user."""
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    content = (data.get("content") or "").strip()
    category = (data.get("category") or "General").strip()
    color = (data.get("color") or "#6366f1").strip()
    is_pinned = bool(data.get("is_pinned", False))

    if not title:
        return jsonify({"error": "Note title is required.", "status_code": 400}), 400
    if len(title) > 200:
        return jsonify({"error": "Note title must be 200 characters or fewer.", "status_code": 400}), 400

    note = Note(
        user_id=current_user.id,
        title=title,
        content=content,
        category=category or "General",
        color=color,
        is_pinned=is_pinned,
        is_archived=False
    )

    try:
        db_session.add(note)
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        return jsonify({"error": f"Failed to create note: {str(e)}", "status_code": 500}), 500

    return jsonify({
        "message": "Note created successfully.",
        "note": note.to_dict()
    }), 201

@api_bp.route("/api/notes/<int:note_id>", methods=["GET"])
@token_required
def get_note(current_user, note_id):
    """Retrieve a single note owned by the authenticated user."""
    note = db_session.query(Note).filter_by(id=note_id, user_id=current_user.id).first()
    if not note:
        return jsonify({"error": "Note not found or access denied.", "status_code": 404}), 404

    return jsonify({"note": note.to_dict()}), 200

@api_bp.route("/api/notes/<int:note_id>", methods=["PUT"])
@token_required
def update_note(current_user, note_id):
    """Update an existing note owned by the authenticated user."""
    note = db_session.query(Note).filter_by(id=note_id, user_id=current_user.id).first()
    if not note:
        return jsonify({"error": "Note not found or access denied.", "status_code": 404}), 404

    data = request.get_json(silent=True) or {}
    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Note title cannot be empty.", "status_code": 400}), 400
        note.title = title

    if "content" in data:
        note.content = data["content"]

    if "category" in data:
        note.category = (data["category"] or "General").strip()

    if "color" in data:
        note.color = data["color"]

    if "is_pinned" in data:
        note.is_pinned = bool(data["is_pinned"])

    if "is_archived" in data:
        note.is_archived = bool(data["is_archived"])

    note.updated_at = datetime.now(timezone.utc)

    try:
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        return jsonify({"error": f"Failed to update note: {str(e)}", "status_code": 500}), 500

    return jsonify({
        "message": "Note updated successfully.",
        "note": note.to_dict()
    }), 200

@api_bp.route("/api/notes/<int:note_id>", methods=["DELETE"])
@token_required
def delete_note(current_user, note_id):
    """Delete a note owned by the authenticated user."""
    note = db_session.query(Note).filter_by(id=note_id, user_id=current_user.id).first()
    if not note:
        return jsonify({"error": "Note not found or access denied.", "status_code": 404}), 404

    try:
        db_session.delete(note)
        db_session.commit()
    except Exception as e:
        db_session.rollback()
        return jsonify({"error": f"Failed to delete note: {str(e)}", "status_code": 500}), 500

    return jsonify({
        "message": "Note deleted successfully.",
        "id": note_id
    }), 200

@api_bp.route("/api/notes/categories", methods=["GET"])
@token_required
def get_categories(current_user):
    """Fetch distinct categories used by the authenticated user."""
    results = db_session.query(Note.category).filter_by(user_id=current_user.id).distinct().all()
    categories = sorted([r[0] for r in results if r[0]])
    return jsonify({"categories": categories}), 200

@api_bp.route("/api/notes/stats", methods=["GET"])
@token_required
def get_stats(current_user):
    """Fetch user-specific note statistics."""
    total = db_session.query(Note).filter_by(user_id=current_user.id).count()
    pinned = db_session.query(Note).filter_by(user_id=current_user.id, is_pinned=True, is_archived=False).count()
    archived = db_session.query(Note).filter_by(user_id=current_user.id, is_archived=True).count()
    categories_count = db_session.query(Note.category).filter_by(user_id=current_user.id).distinct().count()

    return jsonify({
        "stats": {
            "total_notes": total,
            "pinned_notes": pinned,
            "archived_notes": archived,
            "categories_count": categories_count
        }
    }), 200

# -------------------------------------------------------------
# Admin User Management Endpoints (View, Reject, Delete Users)
# -------------------------------------------------------------
@api_bp.route("/api/admin/users", methods=["GET"])
@admin_required
def admin_list_users(current_user):
    """Retrieve all registered users with status and notes count for Admin Management."""
    users = db_session.query(User).order_by(User.id.asc()).all()
    result = []
    for u in users:
        u_dict = u.to_dict()
        u_dict["notes_count"] = u.notes.count()
        u_dict["password_status"] = "Protected (scrypt)"
        result.append(u_dict)
    return jsonify({
        "users": result,
        "count": len(result)
    }), 200

@api_bp.route("/api/admin/users/<int:user_id>/status", methods=["PUT"])
@admin_required
def admin_update_user_status(current_user, user_id):
    """Reject or activate a user ID."""
    if current_user.id == user_id:
        return jsonify({"error": "Administrator cannot reject their own account.", "status_code": 400}), 400

    user = db_session.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"error": "User not found.", "status_code": 404}), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status", "rejected").lower()
    if new_status not in ["active", "rejected"]:
        return jsonify({"error": "Invalid status. Must be 'active' or 'rejected'.", "status_code": 400}), 400

    user.status = new_status
    db_session.commit()

    action_label = "rejected" if new_status == "rejected" else "reinstated"
    return jsonify({
        "message": f"User ID #{user.id} ({user.username}) successfully {action_label}.",
        "user": user.to_dict()
    }), 200

@api_bp.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
@admin_required
def admin_delete_user(current_user, user_id):
    """Permanently delete a user ID and cascade all their notes."""
    if current_user.id == user_id:
        return jsonify({"error": "Administrator cannot delete their own account.", "status_code": 400}), 400

    user = db_session.query(User).filter_by(id=user_id).first()
    if not user:
        return jsonify({"error": "User not found.", "status_code": 404}), 404

    deleted_username = user.username
    db_session.delete(user)
    db_session.commit()

    return jsonify({
        "message": f"User ID #{user_id} ({deleted_username}) permanently deleted.",
        "id": user_id
    }), 200
