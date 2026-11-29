import time
from flask import Flask, jsonify, request, g
from app.config import Config
from app.database import init_db, db_session
from app.logger import setup_logger
from app.metrics import HTTP_REQUESTS_TOTAL, HTTP_REQUEST_DURATION_SECONDS

def create_app(config_class=Config):
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(config_class)

    # Initialize Logger
    logger = setup_logger("notes-app", app.config.get("LOG_LEVEL", "INFO"))
    app.logger = logger

    # Initialize Database
    init_db(app.config.get("SQLALCHEMY_DATABASE_URI"))

    # Teardown database session after each request
    @app.teardown_appcontext
    def shutdown_session(exception=None):
        if db_session:
            db_session.remove()

    # Request metrics tracking
    @app.before_request
    def before_request():
        g.start_time = time.time()

    @app.after_request
    def after_request(response):
        if hasattr(g, "start_time"):
            duration = time.time() - g.start_time
            endpoint = request.endpoint or "unknown"
            HTTP_REQUEST_DURATION_SECONDS.labels(endpoint=endpoint).observe(duration)
            HTTP_REQUESTS_TOTAL.labels(
                method=request.method,
                endpoint=endpoint,
                status=response.status_code
            ).inc()
        return response

    # Global Error Handlers for structured user-facing JSON
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({"error": "Bad Request: Check your input data.", "status_code": 400}), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({"error": "Unauthorized: Authentication required.", "status_code": 401}), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({"error": "Forbidden: You do not have permission to access this resource.", "status_code": 403}), 403

    @app.errorhandler(404)
    def not_found(error):
        # If API route, return JSON; else default
        if request.path.startswith("/api/"):
            return jsonify({"error": "Resource not found.", "status_code": 404}), 404
        return jsonify({"error": "Endpoint not found.", "status_code": 404}), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({"error": "Method Not Allowed on this endpoint.", "status_code": 405}), 405

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"Internal server error: {str(error)}")
        return jsonify({"error": "Internal server error. Please try again later.", "status_code": 500}), 500

    # Register Blueprints
    from app.routes import api_bp
    app.register_blueprint(api_bp)

    return app
