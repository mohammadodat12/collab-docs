"""Test setup shared by all test files.

The tests use their own temporary SQLite file, never the real database.
DATABASE_URL must be set BEFORE the app is imported, because app/database.py
reads it at import time.
"""
import os
import tempfile

_test_dir = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(_test_dir, "test.db").replace("\\", "/")

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.seed import seed_users


@pytest.fixture(autouse=True)
def fresh_database():
    """Before every test: empty tables plus the three seeded users."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_users(db)
    db.close()
    yield


@pytest.fixture
def login():
    """Returns a function: login("alice") gives a browser-like client logged in as alice.

    Each client keeps its own cookies, so one test can act as several users.
    """

    def _login(username: str) -> TestClient:
        client = TestClient(app)
        response = client.post("/api/login", json={"username": username})
        assert response.status_code == 200
        return client

    return _login


@pytest.fixture
def anonymous():
    """A client that is not logged in."""
    return TestClient(app)


def create_document(client: TestClient, title: str = "My doc") -> int:
    """Helper: create a document and return its id."""
    response = client.post("/api/documents", json={"title": title})
    assert response.status_code == 201
    return response.json()["id"]
