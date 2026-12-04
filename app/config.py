import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Config:
    """Base configuration loaded from environment variables."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-cloud-native-super-secret-key-change-in-prod")
    JWT_SECRET = os.getenv("JWT_SECRET", SECRET_KEY)
    JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))

    # Database config: defaults to SQLite in project root for local dev, PostgreSQL in Docker/K8s/Cloud
    # On Vercel serverless without DATABASE_URL, root filesystem is read-only so fallback to /tmp/notes.db
    IS_VERCEL = bool(os.getenv("VERCEL"))
    HAS_EXTERNAL_DB = bool(os.getenv("DATABASE_URL"))
    default_db = "sqlite:////tmp/notes.db" if IS_VERCEL else f"sqlite:///{os.path.join(BASE_DIR, 'notes.db')}"

    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", default_db)
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        # Fix for legacy PostgreSQL URI schemes (Render, Heroku, Neon, Supabase)
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = os.getenv("SQL_DEBUG", "false").lower() == "true"

    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
    ENVIRONMENT = os.getenv("ENVIRONMENT", "production")
    PORT = int(os.getenv("PORT", "5000"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

class TestConfig(Config):
    """Configuration for testing with an in-memory database."""
    TESTING = True
    IS_VERCEL = False
    HAS_EXTERNAL_DB = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_EXPIRATION_HOURS = 1
