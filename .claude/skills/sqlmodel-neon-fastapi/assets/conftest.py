"""
Pytest fixtures for FastAPI + SQLModel testing with NEON.

Usage:
    Copy this file to your tests/ directory.
    Tests automatically get isolated database sessions with rollback.
"""

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

# Import your app and get_session dependency
# from app.main import app
# from app.database import get_session


@pytest.fixture(name="engine")
def engine_fixture():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    yield engine
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="session")
def session_fixture(engine):
    """Create a new session for each test with automatic rollback."""
    with Session(engine) as session:
        yield session
        session.rollback()


@pytest.fixture(name="client")
def client_fixture(session):
    """Create test client with overridden database session."""

    def get_session_override():
        yield session

    # Uncomment when using with actual app:
    # app.dependency_overrides[get_session] = get_session_override

    # Replace 'app' with your actual FastAPI application
    # with TestClient(app) as client:
    #     yield client

    # app.dependency_overrides.clear()

    # Placeholder - replace with actual app
    yield None


# ============================================================
# Example test using fixtures
# ============================================================

# def test_create_hero(client, session):
#     response = client.post(
#         "/heroes/",
#         json={"name": "Spider-Man", "secret_name": "Peter Parker", "age": 25}
#     )
#     assert response.status_code == 201
#     data = response.json()
#     assert data["name"] == "Spider-Man"
#     assert "id" in data
#
#     # Verify in database
#     hero = session.get(Hero, data["id"])
#     assert hero is not None
#     assert hero.name == "Spider-Man"


# ============================================================
# Fixture for NEON testing (real database)
# ============================================================

# @pytest.fixture(name="neon_engine")
# def neon_engine_fixture():
#     """Use real NEON database for integration tests."""
#     import os
#     from dotenv import load_dotenv
#     load_dotenv()
#
#     engine = create_engine(
#         os.getenv("DATABASE_URL"),
#         pool_pre_ping=True,
#     )
#     SQLModel.metadata.create_all(engine)
#     yield engine
#     # Optional: Clean up test data
#     # SQLModel.metadata.drop_all(engine)
