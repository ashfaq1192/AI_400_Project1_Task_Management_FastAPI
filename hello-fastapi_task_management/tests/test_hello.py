"""
Tests for hello-fastapi root and health endpoints.
"""

import pytest
from fastapi.testclient import TestClient


class TestRootEndpoint:
    """Test the root endpoint."""

    def test_root_returns_200(self, client: TestClient):
        """Test that root endpoint returns 200 OK."""
        response = client.get("/")
        assert response.status_code == 200

    def test_root_returns_hello_message(self, client: TestClient):
        """Test that root endpoint returns hello message."""
        response = client.get("/")
        data = response.json()
        assert "message" in data
        assert "Hello" in data["message"]


class TestHealthEndpoint:
    """Tests for health endpoint."""

    def test_health_returns_200(self, client: TestClient):
        """Test health endpoint returns 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_status(self, client: TestClient):
        """Test health endpoint returns healthy status."""
        response = client.get("/health")
        assert response.json()["status"] == "healthy"


@pytest.mark.parametrize("endpoint,expected_status", [
    ("/", 200),
    ("/nonexistent", 404),
])
def test_endpoint_status_codes(client: TestClient, endpoint: str, expected_status: int):
    """Test multiple endpoints with expected status codes."""
    response = client.get(endpoint)
    assert response.status_code == expected_status
