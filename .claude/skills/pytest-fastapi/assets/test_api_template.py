"""
FastAPI Test Template
Copy and customize for your API endpoints.
"""
import pytest
from fastapi.testclient import TestClient


class TestHealthEndpoints:
    """Test health check and root endpoints."""

    def test_root(self, client: TestClient):
        response = client.get("/")
        assert response.status_code == 200

    def test_health_check(self, client: TestClient):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"


class TestCRUDEndpoints:
    """Test CRUD operations for a resource."""

    def test_create_item(self, client: TestClient, sample_item: dict):
        response = client.post("/items/", json=sample_item)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_item["name"]
        assert "id" in data

    def test_read_item(self, client: TestClient):
        # Create first
        response = client.post("/items/", json={"name": "Test", "price": 10.0})
        item_id = response.json()["id"]

        # Read
        response = client.get(f"/items/{item_id}")
        assert response.status_code == 200
        assert response.json()["id"] == item_id

    def test_read_item_not_found(self, client: TestClient):
        response = client.get("/items/99999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()

    def test_update_item(self, client: TestClient, sample_item: dict):
        # Create
        response = client.post("/items/", json=sample_item)
        item_id = response.json()["id"]

        # Update
        updated_data = {"name": "Updated Item", "price": 39.99}
        response = client.put(f"/items/{item_id}", json=updated_data)
        assert response.status_code == 200
        assert response.json()["name"] == "Updated Item"

    def test_delete_item(self, client: TestClient, sample_item: dict):
        # Create
        response = client.post("/items/", json=sample_item)
        item_id = response.json()["id"]

        # Delete
        response = client.delete(f"/items/{item_id}")
        assert response.status_code == 204

        # Verify deleted
        response = client.get(f"/items/{item_id}")
        assert response.status_code == 404

    def test_list_items(self, client: TestClient):
        response = client.get("/items/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)


class TestValidation:
    """Test input validation."""

    def test_create_item_missing_required_field(self, client: TestClient):
        response = client.post("/items/", json={"description": "No name"})
        assert response.status_code == 422

    def test_create_item_invalid_type(self, client: TestClient):
        response = client.post("/items/", json={"name": "Test", "price": "invalid"})
        assert response.status_code == 422


class TestAuthentication:
    """Test protected endpoints."""

    def test_protected_endpoint_no_auth(self, client: TestClient):
        response = client.get("/protected/")
        assert response.status_code == 401

    def test_protected_endpoint_with_auth(self, client: TestClient, auth_headers: dict):
        response = client.get("/protected/", headers=auth_headers)
        assert response.status_code == 200


# =============================================================================
# Async Test Examples (requires pytest-asyncio)
# =============================================================================

@pytest.mark.asyncio
async def test_async_endpoint(async_client):
    """Test an async endpoint."""
    response = await async_client.get("/async-endpoint")
    assert response.status_code == 200


# =============================================================================
# Parametrized Tests
# =============================================================================

@pytest.mark.parametrize("endpoint,expected_status", [
    ("/", 200),
    ("/health", 200),
    ("/items/", 200),
    ("/nonexistent", 404),
])
def test_endpoint_status_codes(client: TestClient, endpoint: str, expected_status: int):
    """Test multiple endpoints with expected status codes."""
    response = client.get(endpoint)
    assert response.status_code == expected_status
