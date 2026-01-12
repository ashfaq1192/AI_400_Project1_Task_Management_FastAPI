# FastAPI Testing Patterns Reference

## Table of Contents
1. [Dependencies](#dependencies)
2. [Project Structure](#project-structure)
3. [Fixtures](#fixtures)
4. [Testing Patterns](#testing-patterns)
5. [Async Testing](#async-testing)
6. [Database Testing](#database-testing)
7. [Mocking](#mocking)
8. [Coverage](#coverage)

## Dependencies

```bash
pip install pytest pytest-asyncio httpx pytest-cov
```

For database testing:
```bash
pip install sqlalchemy aiosqlite
```

## Project Structure

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI app
│   ├── database.py       # DB connection
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic schemas
│   └── routers/
│       └── items.py
└── tests/
    ├── __init__.py
    ├── conftest.py       # Fixtures
    ├── test_main.py      # Root endpoint tests
    └── test_items.py     # Item endpoint tests
```

## Fixtures

### Basic TestClient
```python
@pytest.fixture
def client():
    from app.main import app
    return TestClient(app)
```

### With Database Override
```python
@pytest.fixture
def client(db):
    from app.main import app
    from app.database import get_db

    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app)
    app.dependency_overrides.clear()
```

### Fixture Scopes
| Scope | Description |
|-------|-------------|
| `function` | New fixture per test (default, most isolated) |
| `class` | Shared within test class |
| `module` | Shared within test file |
| `session` | Shared across all tests |

## Testing Patterns

### CRUD Testing Pattern
```python
class TestItemsCRUD:
    def test_create(self, client, sample_data):
        response = client.post("/items/", json=sample_data)
        assert response.status_code == 201
        assert response.json()["name"] == sample_data["name"]

    def test_read(self, client, created_item):
        response = client.get(f"/items/{created_item['id']}")
        assert response.status_code == 200

    def test_update(self, client, created_item):
        response = client.put(
            f"/items/{created_item['id']}",
            json={"name": "Updated"}
        )
        assert response.status_code == 200

    def test_delete(self, client, created_item):
        response = client.delete(f"/items/{created_item['id']}")
        assert response.status_code == 204
```

### Validation Testing
```python
def test_invalid_input(client):
    response = client.post("/items/", json={"invalid": "data"})
    assert response.status_code == 422
    assert "detail" in response.json()
```

### Error Response Testing
```python
def test_not_found(client):
    response = client.get("/items/99999")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()
```

### Parametrized Tests
```python
@pytest.mark.parametrize("endpoint,status", [
    ("/", 200),
    ("/health", 200),
    ("/nonexistent", 404),
])
def test_endpoints(client, endpoint, status):
    assert client.get(endpoint).status_code == status
```

## Async Testing

### Configuration (pytest.ini or pyproject.toml)
```ini
[pytest]
asyncio_mode = auto
```

### Async Client Fixture
```python
@pytest.fixture
async def async_client():
    from httpx import AsyncClient, ASGITransport
    from app.main import app

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as client:
        yield client
```

### Async Tests
```python
@pytest.mark.asyncio
async def test_async_endpoint(async_client):
    response = await async_client.get("/async-data")
    assert response.status_code == 200
```

## Database Testing

### SQLite In-Memory Setup
```python
SQLALCHEMY_TEST_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
```

### Transaction Rollback Pattern
```python
@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()
```

### Factory Fixtures
```python
@pytest.fixture
def create_item(db):
    def _create(name="Test", price=10.0):
        item = Item(name=name, price=price)
        db.add(item)
        db.commit()
        db.refresh(item)
        return item
    return _create
```

## Mocking

### Mock External Services
```python
from unittest.mock import patch, AsyncMock

def test_with_mock(client):
    with patch("app.services.external_api") as mock:
        mock.return_value = {"data": "mocked"}
        response = client.get("/external")
        assert response.status_code == 200
```

### Mock Async Functions
```python
@pytest.mark.asyncio
async def test_async_mock(async_client):
    with patch("app.services.fetch_data", new_callable=AsyncMock) as mock:
        mock.return_value = {"result": "mocked"}
        response = await async_client.get("/data")
        assert response.status_code == 200
```

### Dependency Override (Preferred for FastAPI)
```python
def test_with_override(client):
    def mock_service():
        return MockService()

    app.dependency_overrides[get_service] = mock_service
    response = client.get("/service-endpoint")
    app.dependency_overrides.clear()
```

## Coverage

### Run with Coverage
```bash
pytest --cov=app --cov-report=html tests/
```

### Coverage Configuration (pyproject.toml)
```toml
[tool.coverage.run]
source = ["app"]
omit = ["*/tests/*", "*/__init__.py"]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "if TYPE_CHECKING:",
]
```

### Minimum Coverage Threshold
```bash
pytest --cov=app --cov-fail-under=80
```
