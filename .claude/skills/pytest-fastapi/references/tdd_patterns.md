# TDD Patterns for FastAPI

## Table of Contents
1. [Core TDD Principles](#core-tdd-principles)
2. [Red-Green-Refactor Examples](#red-green-refactor-examples)
3. [TDD Workflow Commands](#tdd-workflow-commands)
4. [Common TDD Patterns](#common-tdd-patterns)
5. [Anti-Patterns to Avoid](#anti-patterns-to-avoid)

## Core TDD Principles

### The Three Laws of TDD
1. Write no production code except to pass a failing test
2. Write only enough of a test to demonstrate a failure
3. Write only enough production code to pass the test

### Benefits
- Tests document expected behavior
- Immediate feedback on design decisions
- Confidence to refactor
- Catches regressions early

## Red-Green-Refactor Examples

### Example: Building a User Registration Endpoint

**Step 1: Red - Write failing test**
```python
def test_register_user(client):
    response = client.post("/users/register", json={
        "email": "new@example.com",
        "password": "securepass123"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "new@example.com"
    assert "id" in response.json()
    assert "password" not in response.json()  # Never expose password
```

Run: `pytest tests/test_users.py::test_register_user -v`
Expected: FAILED (endpoint doesn't exist)

**Step 2: Green - Minimal implementation**
```python
# app/routers/users.py
from pydantic import BaseModel, EmailStr

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str

@router.post("/register", status_code=201, response_model=UserResponse)
def register_user(user: UserCreate):
    return {"id": 1, "email": user.email}
```

Run: `pytest tests/test_users.py::test_register_user -v`
Expected: PASSED

**Step 3: Refactor - Add real logic**
```python
@router.post("/register", status_code=201, response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    hashed = hash_password(user.password)
    db_user = User(email=user.email, hashed_password=hashed)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

**Step 4: Add edge case tests (new Red cycle)**
```python
def test_register_duplicate_email(client, existing_user):
    response = client.post("/users/register", json={
        "email": existing_user.email,  # Already exists
        "password": "newpass123"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]

def test_register_invalid_email(client):
    response = client.post("/users/register", json={
        "email": "not-an-email",
        "password": "pass123"
    })
    assert response.status_code == 422
```

## TDD Workflow Commands

### Watch Mode Setup
```bash
# Install pytest-watch
pip install pytest-watch

# Basic watch (reruns all tests on change)
ptw

# Watch specific test file
ptw tests/test_users.py

# With coverage
ptw -- --cov=app

# Verbose with specific markers
ptw -- -v -m "not slow"

# Clear screen between runs
ptw --clear
```

### Focused Testing
```bash
# Run single test
pytest tests/test_users.py::test_register_user -v

# Run tests matching pattern
pytest -k "register" -v

# Stop on first failure (fail fast)
pytest -x

# Run last failed tests only
pytest --lf

# Run failed first, then rest
pytest --ff
```

## Common TDD Patterns

### Test Doubles Matrix
| Double | Purpose | Example Use |
|--------|---------|-------------|
| Mock | Verify interactions | Check email service was called |
| Stub | Provide canned responses | Return fake user from DB |
| Fake | Simplified implementation | In-memory database |
| Spy | Record calls for inspection | Log method call count |

### Arrange-Act-Assert Pattern
```python
def test_apply_discount(client, sample_order):
    # Arrange
    discount_code = "SAVE20"
    original_total = sample_order["total"]

    # Act
    response = client.post(
        f"/orders/{sample_order['id']}/apply-discount",
        json={"code": discount_code}
    )

    # Assert
    assert response.status_code == 200
    assert response.json()["total"] == original_total * 0.8
```

### Given-When-Then (BDD Style)
```python
def test_user_can_cancel_pending_order(client, pending_order, auth_headers):
    """
    Given: A pending order exists for the user
    When: The user requests to cancel the order
    Then: The order status should be 'cancelled'
    """
    response = client.post(
        f"/orders/{pending_order['id']}/cancel",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
```

### Factory Fixtures for TDD
```python
@pytest.fixture
def create_order(client, auth_headers):
    """Factory fixture to create orders in different states."""
    def _create(status="pending", items=None):
        items = items or [{"product_id": 1, "quantity": 1}]
        response = client.post(
            "/orders/",
            json={"items": items},
            headers=auth_headers
        )
        order = response.json()

        if status != "pending":
            # Update status for test setup
            client.patch(
                f"/orders/{order['id']}/status",
                json={"status": status}
            )

        return order
    return _create

# Usage in tests
def test_cannot_cancel_shipped_order(client, create_order, auth_headers):
    order = create_order(status="shipped")
    response = client.post(f"/orders/{order['id']}/cancel", headers=auth_headers)
    assert response.status_code == 400
```

## Anti-Patterns to Avoid

### 1. Testing Implementation, Not Behavior
```python
# Bad: Tests internal implementation
def test_user_saved_to_database(client, db):
    client.post("/users/", json={"email": "test@example.com"})
    assert db.query(User).filter_by(email="test@example.com").first()

# Good: Tests observable behavior
def test_created_user_can_be_retrieved(client):
    create_response = client.post("/users/", json={"email": "test@example.com"})
    user_id = create_response.json()["id"]

    get_response = client.get(f"/users/{user_id}")
    assert get_response.json()["email"] == "test@example.com"
```

### 2. Skipping the Red Phase
Always verify the test fails first! A test that passes without implementation might be:
- Testing the wrong thing
- Not actually asserting anything meaningful
- Already covered by existing code

### 3. Writing Too Much Before Testing
```python
# Bad: Wrote entire feature, then added tests
def test_entire_checkout_flow(client):
    # 100 lines of setup and assertions
    ...

# Good: Incremental tests for each behavior
def test_add_item_to_cart(client): ...
def test_calculate_cart_total(client): ...
def test_apply_shipping(client): ...
def test_process_payment(client): ...
def test_create_order_from_cart(client): ...
```

### 4. Not Refactoring
The refactor step is essential:
- Extract repeated test setup into fixtures
- Simplify production code once tests pass
- Remove duplication between tests
- Improve naming for clarity
