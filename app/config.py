import os

class Config:
    """Base configuration loaded from environment variables."""
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-cloud-native-super-secret-key-change-in-prod")
    JWT_SECRET = os.getenv("JWT_SECRET", SECRET_KEY)
    JWT_EXPIRATION_HOURS = int(os.getenv("JWT_EXPIRATION_HOURS", "24"))
    
    # Database config: defaults to SQLite for local development and PostgreSQL for containerized deployments
    # On Vercel serverless, root filesystem is read-only, so fallback to /tmp/notes.db
    default_db = "sqlite:////tmp/notes.db" if os.getenv("VERCEL") else "sqlite:///notes.db"
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", default_db)
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        # Fix for Heroku/legacy PostgreSQL URI scheme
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
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_EXPIRATION_HOURS = 1
