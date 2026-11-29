import pytest
from app import create_app
from app.config import TestConfig
from app.database import Base, get_engine, init_db, db_session
from app.models import User, Note

@pytest.fixture(scope="session")
def app():
    """Create test application instance with in-memory database."""
    test_app = create_app(TestConfig)
    return test_app

@pytest.fixture(scope="function")
def client(app):
    """Provide Flask test client with clean isolated tables per test."""
    with app.app_context():
        db_session.remove()
        engine = get_engine(app.config["SQLALCHEMY_DATABASE_URI"])
        Base.metadata.create_all(bind=engine)
        # Clear all rows
        db_session.query(Note).delete()
        db_session.query(User).delete()
        db_session.commit()

        with app.test_client() as test_client:
            yield test_client
            
        db_session.remove()

@pytest.fixture(scope="function")
def auth_user(client):
    """Create test user and return credentials and JWT auth header."""
    user_payload = {
        "username": "student_tester",
        "email": "tester@university.edu",
        "password": "Password123!"
    }
    res = client.post("/api/auth/register", json=user_payload)
    assert res.status_code == 201, f"Register failed: {res.get_data(as_text=True)}"
    data = res.get_json()
    token = data["token"]
    user_id = data["user"]["id"]
    headers = {"Authorization": f"Bearer {token}"}
    return {
        "user_id": user_id,
        "username": user_payload["username"],
        "email": user_payload["email"],
        "token": token,
        "headers": headers
    }

@pytest.fixture(scope="function")
def second_user(client):
    """Create second user to verify data isolation."""
    user_payload = {
        "username": "other_student",
        "email": "other@university.edu",
        "password": "OtherPassword123!"
    }
    res = client.post("/api/auth/register", json=user_payload)
    assert res.status_code == 201, f"Register failed: {res.get_data(as_text=True)}"
    data = res.get_json()
    token = data["token"]
    return {
        "user_id": data["user"]["id"],
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"}
    }
