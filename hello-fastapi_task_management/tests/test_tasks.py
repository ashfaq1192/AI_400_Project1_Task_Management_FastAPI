"""
Comprehensive tests for Task CRUD endpoints.
Following TDD patterns from pytest-fastapi skill.
"""

import pytest
from fastapi.testclient import TestClient


class TestCreateTask:
    """Tests for POST /tasks/ endpoint."""

    def test_create_task_returns_201(self, client: TestClient):
        """Test creating a task returns 201 Created."""
        response = client.post("/tasks/", json={"title": "Test task"})
        assert response.status_code == 201

    def test_create_task_returns_id(self, client: TestClient):
        """Test created task has an ID."""
        response = client.post("/tasks/", json={"title": "Test task"})
        data = response.json()
        assert "id" in data
        assert isinstance(data["id"], int)

    def test_create_task_returns_title(self, client: TestClient):
        """Test created task returns the title."""
        response = client.post("/tasks/", json={"title": "My task"})
        assert response.json()["title"] == "My task"

    def test_create_task_with_all_fields(self, client: TestClient):
        """Test creating a task with all fields."""
        task_data = {
            "title": "Complete project",
            "description": "Finish the API implementation",
            "completed": False,
            "priority": "high",
        }
        response = client.post("/tasks/", json=task_data)
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["completed"] == task_data["completed"]
        assert data["priority"] == task_data["priority"]

    def test_create_task_has_created_at(self, client: TestClient):
        """Test created task has created_at timestamp."""
        response = client.post("/tasks/", json={"title": "Test task"})
        data = response.json()
        assert "created_at" in data

    def test_create_task_defaults(self, client: TestClient):
        """Test created task has correct default values."""
        response = client.post("/tasks/", json={"title": "Test task"})
        data = response.json()
        assert data["completed"] is False
        assert data["priority"] == "medium"
        assert data["description"] is None


class TestReadTasks:
    """Tests for GET /tasks/ endpoint."""

    def test_read_tasks_returns_list(self, client: TestClient):
        """Test listing tasks returns a list."""
        response = client.get("/tasks/")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_read_tasks_empty_initially(self, client: TestClient):
        """Test tasks list is empty initially."""
        response = client.get("/tasks/")
        assert response.json() == []

    def test_read_tasks_after_create(self, client: TestClient):
        """Test tasks list contains created task."""
        client.post("/tasks/", json={"title": "Test task"})
        response = client.get("/tasks/")
        assert len(response.json()) == 1

    def test_read_tasks_pagination_offset(self, client: TestClient):
        """Test pagination offset works."""
        # Create 3 tasks
        for i in range(3):
            client.post("/tasks/", json={"title": f"Task {i}"})

        response = client.get("/tasks/?offset=1")
        data = response.json()
        assert len(data) == 2

    def test_read_tasks_pagination_limit(self, client: TestClient):
        """Test pagination limit works."""
        # Create 5 tasks
        for i in range(5):
            client.post("/tasks/", json={"title": f"Task {i}"})

        response = client.get("/tasks/?limit=3")
        data = response.json()
        assert len(data) == 3

    def test_read_tasks_filter_by_completed(self, client: TestClient):
        """Test filtering tasks by completed status."""
        # Create completed and incomplete tasks
        client.post("/tasks/", json={"title": "Incomplete", "completed": False})
        client.post("/tasks/", json={"title": "Complete", "completed": True})

        response = client.get("/tasks/?completed=true")
        data = response.json()
        assert len(data) == 1
        assert data[0]["title"] == "Complete"

    def test_read_tasks_filter_by_priority(self, client: TestClient):
        """Test filtering tasks by priority."""
        client.post("/tasks/", json={"title": "Low", "priority": "low"})
        client.post("/tasks/", json={"title": "High", "priority": "high"})

        response = client.get("/tasks/?priority=high")
        data = response.json()
        assert len(data) == 1
        assert data[0]["priority"] == "high"


class TestReadTask:
    """Tests for GET /tasks/{task_id} endpoint."""

    def test_read_task_by_id(self, client: TestClient):
        """Test getting a single task by ID."""
        create_response = client.post("/tasks/", json={"title": "Test task"})
        task_id = create_response.json()["id"]

        response = client.get(f"/tasks/{task_id}")
        assert response.status_code == 200
        assert response.json()["id"] == task_id

    def test_read_task_not_found_returns_404(self, client: TestClient):
        """Test getting non-existent task returns 404."""
        response = client.get("/tasks/99999")
        assert response.status_code == 404
        assert response.json()["detail"] == "Task not found"


class TestUpdateTask:
    """Tests for PATCH /tasks/{task_id} endpoint."""

    def test_update_task_title(self, client: TestClient):
        """Test updating a task title."""
        create_response = client.post("/tasks/", json={"title": "Original"})
        task_id = create_response.json()["id"]

        response = client.patch(f"/tasks/{task_id}", json={"title": "Updated"})
        assert response.status_code == 200
        assert response.json()["title"] == "Updated"

    def test_update_task_completed(self, client: TestClient):
        """Test marking a task as completed."""
        create_response = client.post("/tasks/", json={"title": "Test task"})
        task_id = create_response.json()["id"]

        response = client.patch(f"/tasks/{task_id}", json={"completed": True})
        assert response.json()["completed"] is True

    def test_update_task_partial(self, client: TestClient):
        """Test partial update preserves other fields."""
        create_response = client.post("/tasks/", json={
            "title": "Test",
            "description": "Description",
            "priority": "high",
        })
        task_id = create_response.json()["id"]

        response = client.patch(f"/tasks/{task_id}", json={"completed": True})
        data = response.json()
        assert data["title"] == "Test"
        assert data["description"] == "Description"
        assert data["priority"] == "high"
        assert data["completed"] is True

    def test_update_task_not_found_returns_404(self, client: TestClient):
        """Test updating non-existent task returns 404."""
        response = client.patch("/tasks/99999", json={"title": "Updated"})
        assert response.status_code == 404


class TestDeleteTask:
    """Tests for DELETE /tasks/{task_id} endpoint."""

    def test_delete_task_returns_204(self, client: TestClient):
        """Test deleting a task returns 204 No Content."""
        create_response = client.post("/tasks/", json={"title": "Test task"})
        task_id = create_response.json()["id"]

        response = client.delete(f"/tasks/{task_id}")
        assert response.status_code == 204

    def test_delete_task_removes_from_list(self, client: TestClient):
        """Test deleted task is removed from list."""
        create_response = client.post("/tasks/", json={"title": "Test task"})
        task_id = create_response.json()["id"]

        client.delete(f"/tasks/{task_id}")
        response = client.get("/tasks/")
        assert len(response.json()) == 0

    def test_delete_task_not_found_returns_404(self, client: TestClient):
        """Test deleting non-existent task returns 404."""
        response = client.delete("/tasks/99999")
        assert response.status_code == 404


class TestValidation:
    """Tests for input validation."""

    def test_create_task_missing_title_returns_422(self, client: TestClient):
        """Test creating task without title returns 422."""
        response = client.post("/tasks/", json={})
        assert response.status_code == 422

    def test_pagination_limit_max_100(self, client: TestClient):
        """Test pagination limit cannot exceed 100."""
        response = client.get("/tasks/?limit=200")
        assert response.status_code == 422
