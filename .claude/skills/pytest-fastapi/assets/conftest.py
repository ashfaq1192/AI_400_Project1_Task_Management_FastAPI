"""
Pytest configuration and fixtures for FastAPI testing.
Copy this file to your tests/ directory and customize as needed.
"""
import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Import your app and database dependencies
# from app.main import app
# from app.database import Base, get_db


# =============================================================================
# Test Database Setup (SQLite in-memory)
# =============================================================================

SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db() -> Generator[Session, None, None]:
    """
    Create a fresh database session for each test.
    Rolls back changes after each test for isolation.
    """
    # Base.metadata.create_all(bind=engine)  # Uncomment when Base is imported
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


# =============================================================================
# FastAPI TestClient Fixtures
# =============================================================================

@pytest.fixture(scope="function")
def client(db: Session) -> Generator[TestClient, None, None]:
    """
    Create a TestClient with database dependency override.
    """
    def override_get_db():
        try:
            yield db
        finally:
            pass

    # Uncomment when app and get_db are imported:
    # app.dependency_overrides[get_db] = override_get_db
    # yield TestClient(app)
    # app.dependency_overrides.clear()

    # Placeholder - replace with your app:
    from fastapi import FastAPI
    test_app = FastAPI()
    yield TestClient(test_app)


# =============================================================================
# Async Client Fixture (for async endpoints)
# =============================================================================

@pytest.fixture(scope="function")
async def async_client(db: Session):
    """
    Async client for testing async endpoints.
    Requires: pip install httpx pytest-asyncio
    """
    from httpx import AsyncClient, ASGITransport

    # Uncomment when app is imported:
    # from app.main import app
    #
    # def override_get_db():
    #     yield db
    #
    # app.dependency_overrides[get_db] = override_get_db
    #
    # async with AsyncClient(
    #     transport=ASGITransport(app=app),
    #     base_url="http://test"
    # ) as ac:
    #     yield ac
    #
    # app.dependency_overrides.clear()

    # Placeholder:
    from fastapi import FastAPI
    test_app = FastAPI()
    async with AsyncClient(
        transport=ASGITransport(app=test_app),
        base_url="http://test"
    ) as ac:
        yield ac


# =============================================================================
# Authentication Fixtures
# =============================================================================

@pytest.fixture
def test_user() -> dict:
    """Sample test user data."""
    return {
        "id": 1,
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123"
    }


@pytest.fixture
def auth_headers(test_user: dict) -> dict:
    """
    Generate authentication headers for protected endpoints.
    Customize based on your auth implementation (JWT, OAuth, etc.)
    """
    # Example for JWT:
    # from app.auth import create_access_token
    # token = create_access_token(data={"sub": test_user["email"]})
    # return {"Authorization": f"Bearer {token}"}

    return {"Authorization": "Bearer test-token"}


# =============================================================================
# Sample Data Fixtures
# =============================================================================

@pytest.fixture
def sample_item() -> dict:
    """Sample item data for CRUD tests."""
    return {
        "name": "Test Item",
        "description": "A test item for unit tests",
        "price": 29.99,
        "is_active": True
    }
