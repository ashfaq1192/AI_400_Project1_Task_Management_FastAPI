# FastAPI API Patterns and Best Practices

This document outlines proven design patterns, best practices, and conventions for building production-ready FastAPI applications.

## Table of Contents

1. [API Design Principles](#api-design-principles)
2. [Versioning Strategies](#versioning-strategies)
3. [Pagination Patterns](#pagination-patterns)
4. [Error Handling](#error-handling)
5. [Rate Limiting](#rate-limiting)
6. [Caching Strategies](#caching-strategies)
7. [Security Best Practices](#security-best-practices)
8. [Documentation Standards](#documentation-standards)
9. [Testing Patterns](#testing-patterns)
10. [Performance Optimization](#performance-optimization)

---

## API Design Principles

### RESTful Resource Naming

```python
# Good: Use plural nouns for collections
@router.get("/tasks")           # GET all tasks
@router.post("/tasks")          # CREATE task
@router.get("/tasks/{id}")      # GET single task
@router.put("/tasks/{id}")      # UPDATE task
@router.delete("/tasks/{id}")   # DELETE task

# Good: Nested resources for relationships
@router.get("/users/{user_id}/tasks")
@router.get("/projects/{project_id}/tasks")

# Bad: Avoid verbs in URLs
@router.get("/getTasks")        # ❌ Don't do this
@router.post("/createTask")     # ❌ Don't do this
```

### HTTP Status Codes

Use appropriate status codes:

```python
from fastapi import status

# Success responses
@router.get("/tasks/{id}")
async def get_task(id: int):
    return task  # 200 OK (implicit)

@router.post("/tasks", status_code=status.HTTP_201_CREATED)
async def create_task(task: TaskCreate):
    return new_task  # 201 Created

@router.delete("/tasks/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(id: int):
    return  # 204 No Content

# Error responses
@router.get("/tasks/{id}")
async def get_task(id: int):
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")  # 404
    return task

@router.post("/tasks")
async def create_task(task: TaskCreate):
    if not authorized:
        raise HTTPException(status_code=403, detail="Not authorized")  # 403
    return new_task
```

### Request/Response Models

Always use Pydantic models for validation:

```python
from pydantic import BaseModel, Field, validator
from typing import Optional

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=5000)
    priority: int = Field(default=1, ge=1, le=5)

    @validator('title')
    def title_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Title cannot be empty')
        return v.strip()

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "Complete project",
                "description": "Finish the API implementation",
                "created_at": "2024-01-01T10:00:00",
                "updated_at": "2024-01-01T10:00:00"
            }
        }
```

---

## Versioning Strategies

### URL Path Versioning (Recommended)

```python
from fastapi import FastAPI, APIRouter

app = FastAPI()

# Version 1 API
v1_router = APIRouter(prefix="/api/v1")

@v1_router.get("/tasks")
async def get_tasks_v1():
    return {"version": "1", "tasks": []}

# Version 2 API with breaking changes
v2_router = APIRouter(prefix="/api/v2")

@v2_router.get("/tasks")
async def get_tasks_v2():
    return {"version": "2", "data": {"tasks": []}}

app.include_router(v1_router, tags=["v1"])
app.include_router(v2_router, tags=["v2"])
```

### Header Versioning

```python
from fastapi import Header, HTTPException

@app.get("/tasks")
async def get_tasks(api_version: str = Header(default="1", alias="X-API-Version")):
    if api_version == "1":
        return get_tasks_v1()
    elif api_version == "2":
        return get_tasks_v2()
    else:
        raise HTTPException(status_code=400, detail="Unsupported API version")
```

---

## Pagination Patterns

### Offset-Based Pagination

```python
from typing import List, Generic, TypeVar
from pydantic import BaseModel, Field

T = TypeVar('T')

class PaginationParams(BaseModel):
    skip: int = Field(0, ge=0, description="Number of items to skip")
    limit: int = Field(10, ge=1, le=100, description="Max items to return")

class PaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    total: int
    skip: int
    limit: int
    has_more: bool

@router.get("/tasks", response_model=PaginatedResponse[Task])
async def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    total = db.query(TaskDB).count()
    tasks = db.query(TaskDB).offset(skip).limit(limit).all()

    return PaginatedResponse(
        items=tasks,
        total=total,
        skip=skip,
        limit=limit,
        has_more=(skip + limit) < total
    )
```

### Cursor-Based Pagination

Better for large datasets and real-time data:

```python
from typing import Optional

class CursorPaginatedResponse(BaseModel, Generic[T]):
    items: List[T]
    next_cursor: Optional[str]
    has_more: bool

@router.get("/tasks", response_model=CursorPaginatedResponse[Task])
async def list_tasks(
    cursor: Optional[str] = None,
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(TaskDB)

    if cursor:
        # Decode cursor (base64 encoded ID)
        cursor_id = decode_cursor(cursor)
        query = query.filter(TaskDB.id > cursor_id)

    tasks = query.order_by(TaskDB.id).limit(limit + 1).all()

    has_more = len(tasks) > limit
    if has_more:
        tasks = tasks[:limit]

    next_cursor = encode_cursor(tasks[-1].id) if has_more else None

    return CursorPaginatedResponse(
        items=tasks,
        next_cursor=next_cursor,
        has_more=has_more
    )
```

---

## Error Handling

### Custom Exception Classes

```python
from fastapi import HTTPException, status

class APIException(HTTPException):
    def __init__(self, status_code: int, detail: str, headers: dict = None):
        super().__init__(status_code=status_code, detail=detail, headers=headers)

class ResourceNotFound(APIException):
    def __init__(self, resource: str, resource_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} with id {resource_id} not found"
        )

class ValidationError(APIException):
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )

class Unauthorized(APIException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

# Usage
@router.get("/tasks/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise ResourceNotFound("Task", task_id)
    return task
```

### Global Exception Handlers

```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "detail": exc.errors(),
            "body": exc.body
        }
    )

@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Database error", "detail": str(exc)}
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error", "detail": "An unexpected error occurred"}
    )
```

---

## Rate Limiting

### Using slowapi

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.get("/tasks")
@limiter.limit("5/minute")
async def get_tasks(request: Request):
    return {"tasks": []}

# Different limits for different endpoints
@app.post("/tasks")
@limiter.limit("10/hour")
async def create_task(request: Request, task: TaskCreate):
    return {"task": task}
```

### Custom Rate Limiting with Redis

```python
import redis
from fastapi import Request, HTTPException
from datetime import datetime, timedelta

redis_client = redis.Redis(host='localhost', port=6379, db=0)

async def rate_limit_check(request: Request, max_requests: int = 100, window: int = 3600):
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"

    current = redis_client.get(key)

    if current is None:
        redis_client.setex(key, window, 1)
        return

    if int(current) >= max_requests:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Try again later."
        )

    redis_client.incr(key)

@app.get("/tasks")
async def get_tasks(request: Request):
    await rate_limit_check(request)
    return {"tasks": []}
```

---

## Caching Strategies

### In-Memory Caching with functools

```python
from functools import lru_cache
from datetime import datetime, timedelta

@lru_cache(maxsize=128)
def get_cached_config(config_name: str):
    # Expensive operation
    return load_config(config_name)
```

### Redis Caching

```python
import json
from typing import Optional

class CacheService:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def get(self, key: str) -> Optional[dict]:
        value = self.redis.get(key)
        return json.loads(value) if value else None

    async def set(self, key: str, value: dict, ttl: int = 3600):
        self.redis.setex(key, ttl, json.dumps(value))

    async def delete(self, key: str):
        self.redis.delete(key)

cache = CacheService(redis_client)

@router.get("/tasks/{task_id}")
async def get_task(task_id: int, db: Session = Depends(get_db)):
    # Try cache first
    cached = await cache.get(f"task:{task_id}")
    if cached:
        return cached

    # Fetch from database
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise ResourceNotFound("Task", task_id)

    # Cache the result
    task_dict = task.__dict__
    await cache.set(f"task:{task_id}", task_dict, ttl=300)

    return task
```

### Response Caching Middleware

```python
from starlette.middleware.base import BaseHTTPMiddleware
import hashlib

class CacheMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method != "GET":
            return await call_next(request)

        cache_key = f"response:{request.url.path}:{request.url.query}"

        cached_response = await cache.get(cache_key)
        if cached_response:
            return JSONResponse(content=cached_response)

        response = await call_next(request)

        if response.status_code == 200:
            body = b""
            async for chunk in response.body_iterator:
                body += chunk
            await cache.set(cache_key, json.loads(body), ttl=60)
            return Response(content=body, media_type=response.media_type)

        return response

app.add_middleware(CacheMiddleware)
```

---

## Security Best Practices

### Input Validation

```python
from pydantic import BaseModel, validator, EmailStr, constr

class UserCreate(BaseModel):
    username: constr(min_length=3, max_length=50, pattern=r'^[a-zA-Z0-9_]+$')
    email: EmailStr
    password: constr(min_length=8)

    @validator('password')
    def password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain digit')
        return v
```

### SQL Injection Prevention

```python
# Good: Use ORM or parameterized queries
task = db.query(TaskDB).filter(TaskDB.id == task_id).first()

# Good: SQLAlchemy with parameters
db.execute(text("SELECT * FROM tasks WHERE id = :id"), {"id": task_id})

# Bad: String interpolation (vulnerable to SQL injection)
db.execute(f"SELECT * FROM tasks WHERE id = {task_id}")  # ❌ Never do this
```

### CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific origins in production
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    max_age=3600,
)
```

### Security Headers

```python
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response

app.add_middleware(SecurityHeadersMiddleware)
```

---

## Documentation Standards

### Comprehensive Endpoint Documentation

```python
@router.post(
    "/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new task",
    description="Creates a new task with the provided information",
    response_description="The created task",
    responses={
        201: {"description": "Task created successfully"},
        422: {"description": "Validation error"},
        401: {"description": "Authentication required"},
    },
    tags=["tasks"]
)
async def create_task(
    task: TaskCreate = Body(..., example={
        "title": "Complete project documentation",
        "description": "Write comprehensive API docs",
        "priority": 3
    }),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new task with the following information:

    - **title**: Task title (required, 1-200 characters)
    - **description**: Detailed description (optional, max 5000 characters)
    - **priority**: Priority level (1-5, default: 1)

    Returns the created task with assigned ID and timestamps.
    """
    new_task = TaskDB(**task.dict(), user_id=current_user.id)
    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task
```

---

## Testing Patterns

### Testing with TestClient

```python
from fastapi.testclient import TestClient
import pytest

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def auth_headers():
    token = create_test_token()
    return {"Authorization": f"Bearer {token}"}

def test_create_task(client, auth_headers):
    response = client.post(
        "/api/v1/tasks",
        json={"title": "Test task", "priority": 2},
        headers=auth_headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test task"
    assert "id" in data

def test_get_nonexistent_task(client, auth_headers):
    response = client.get("/api/v1/tasks/99999", headers=auth_headers)
    assert response.status_code == 404
```

### Testing with Database Fixtures

```python
@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    yield session
    session.close()

@pytest.fixture
def test_task(db_session):
    task = TaskDB(title="Test task", priority=1)
    db_session.add(task)
    db_session.commit()
    return task

def test_update_task(client, test_task, auth_headers):
    response = client.put(
        f"/api/v1/tasks/{test_task.id}",
        json={"title": "Updated task"},
        headers=auth_headers
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Updated task"
```

---

## Performance Optimization

### Database Query Optimization

```python
from sqlalchemy.orm import joinedload, selectinload

# Bad: N+1 query problem
tasks = db.query(TaskDB).all()
for task in tasks:
    print(task.user.name)  # Triggers separate query for each task

# Good: Eager loading
tasks = db.query(TaskDB).options(joinedload(TaskDB.user)).all()
for task in tasks:
    print(task.user.name)  # No additional queries

# Good: Select specific columns
tasks = db.query(TaskDB.id, TaskDB.title).all()
```

### Connection Pooling

```python
from sqlalchemy import create_engine

engine = create_engine(
    DATABASE_URL,
    pool_size=20,          # Number of connections to keep open
    max_overflow=10,       # Additional connections if pool is full
    pool_pre_ping=True,    # Verify connections before using
    pool_recycle=3600,     # Recycle connections after 1 hour
)
```

### Async Background Tasks

```python
from fastapi import BackgroundTasks

def send_notification(email: str, message: str):
    # Time-consuming task
    time.sleep(5)
    send_email(email, message)

@router.post("/tasks")
async def create_task(
    task: TaskCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    new_task = TaskDB(**task.dict())
    db.add(new_task)
    db.commit()

    # Run in background
    background_tasks.add_task(send_notification, "admin@example.com", "New task created")

    db.refresh(new_task)
    return new_task
```

---

These patterns and best practices will help you build robust, scalable, and maintainable FastAPI applications. Always consider your specific use case and adapt these patterns accordingly.
