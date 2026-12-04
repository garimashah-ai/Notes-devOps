import os
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool, NullPool

Base = declarative_base()

_session_factory = sessionmaker(autocommit=False, autoflush=False)
db_session = scoped_session(_session_factory)
_engine = None

def get_engine(database_uri=None):
    global _engine
    if database_uri:
        if database_uri.startswith("sqlite"):
            if ":memory:" in database_uri:
                return create_engine(database_uri, connect_args={"check_same_thread": False}, poolclass=StaticPool)
            return create_engine(database_uri, connect_args={"check_same_thread": False})
        if os.getenv("VERCEL"):
            return create_engine(database_uri, pool_pre_ping=True, poolclass=NullPool)
        return create_engine(database_uri, pool_pre_ping=True, pool_recycle=300)
    if _engine is None:
        uri = os.getenv("DATABASE_URL", "sqlite:///notes.db")
        if uri.startswith("postgres://"):
            uri = uri.replace("postgres://", "postgresql://", 1)
        if uri.startswith("sqlite"):
            _engine = create_engine(uri, connect_args={"check_same_thread": False})
        elif os.getenv("VERCEL"):
            _engine = create_engine(uri, pool_pre_ping=True, poolclass=NullPool)
        else:
            _engine = create_engine(uri, pool_pre_ping=True, pool_recycle=300)
    return _engine

def _migrate_schema(engine):
    """Safely add newly introduced columns to existing databases without dropping data."""
    try:
        inspector = inspect(engine)
        if "users" in inspector.get_table_names():
            existing_cols = {col["name"] for col in inspector.get_columns("users")}
            with engine.begin() as conn:
                if "is_admin" not in existing_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN is_admin BOOLEAN NOT NULL DEFAULT FALSE"))
                if "status" not in existing_cols:
                    conn.execute(text("ALTER TABLE users ADD COLUMN status VARCHAR(20) NOT NULL DEFAULT 'active'"))
    except Exception:
        pass

def init_db(database_uri=None):
    global _engine, db_session
    _engine = get_engine(database_uri)
    db_session.configure(bind=_engine)

    # Import models so tables are registered with Base metadata
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=_engine)
    _migrate_schema(_engine)
    return db_session
