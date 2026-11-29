from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, scoped_session
from sqlalchemy.pool import StaticPool
import os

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
        return create_engine(database_uri, pool_pre_ping=True)
    if _engine is None:
        uri = os.getenv("DATABASE_URL", "sqlite:///notes.db")
        if uri.startswith("postgres://"):
            uri = uri.replace("postgres://", "postgresql://", 1)
        if uri.startswith("sqlite"):
            _engine = create_engine(uri, connect_args={"check_same_thread": False})
        else:
            _engine = create_engine(uri, pool_pre_ping=True)
    return _engine

def init_db(database_uri=None):
    global _engine, db_session
    _engine = get_engine(database_uri)
    db_session.configure(bind=_engine)
    
    # Import models so tables are registered with Base metadata
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=_engine)
    return db_session
