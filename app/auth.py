import jwt
from datetime import datetime, timedelta, timezone
from functools import wraps
from flask import request, jsonify, current_app
from app.database import db_session
from app.models import User

def generate_jwt(user_id: int, username: str, email: str) -> str:
    """Generate a signed JWT token valid for the configured duration."""
    exp_hours = current_app.config.get("JWT_EXPIRATION_HOURS", 24)
    payload = {
        "sub": str(user_id),
        "username": username,
        "email": email,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc) + timedelta(hours=exp_hours),
        "iss": "cloudnative-notes-auth"
    }
    secret = current_app.config.get("JWT_SECRET")
    return jwt.encode(payload, secret, algorithm="HS256")

def decode_jwt(token: str) -> dict:
    """Decode and validate a JWT token."""
    secret = current_app.config.get("JWT_SECRET")
    return jwt.decode(token, secret, algorithms=["HS256"])

def token_required(f):
    """Decorator to require and validate Bearer JWT token on API routes."""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", None)
        if not auth_header:
            return jsonify({
                "error": "Authentication token is missing. Please log in.",
                "status_code": 401
            }), 401

        parts = auth_header.split(" ")
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "Invalid token header format. Use: 'Bearer <token>'.",
                "status_code": 401
            }), 401

        token = parts[1]
        try:
            payload = decode_jwt(token)
            user_id = int(payload["sub"])
            user = db_session.query(User).filter_by(id=user_id).first()
            if not user:
                return jsonify({
                    "error": "User account corresponding to token no longer exists.",
                    "status_code": 401
                }), 401
            if getattr(user, "status", "active") == "rejected":
                return jsonify({
                    "error": "This user ID has been rejected/suspended by administrator. Access revoked.",
                    "status_code": 403
                }), 403
        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "Authentication token has expired. Please log in again.",
                "status_code": 401
            }), 401
        except (jwt.InvalidTokenError, Exception) as e:
            return jsonify({
                "error": f"Invalid or malformed authentication token: {str(e)}",
                "status_code": 401
            }), 401

        return f(current_user=user, *args, **kwargs)

    return decorated

def admin_required(f):
    """Decorator to require administrator access for management routes."""
    @wraps(f)
    @token_required
    def decorated(current_user, *args, **kwargs):
        if not getattr(current_user, "is_admin", False) and current_user.username.lower() != "admin":
            return jsonify({
                "error": "Access denied: Administrator privileges required.",
                "status_code": 403
            }), 403
        return f(current_user=current_user, *args, **kwargs)
    return decorated
