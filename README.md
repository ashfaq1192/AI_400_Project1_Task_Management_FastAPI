# Task Management API

A production-ready CRUD API for task management built with **FastAPI**, **SQLModel**, and **NEON PostgreSQL**. This project demonstrates AI-assisted development using custom Claude Code skills.

## Overview

This repository contains:

1. **Custom Claude Code Skills** - Four specialized skills created using the `skill-creator-pro` skill
2. **Task Management API** - A complete FastAPI application built using the three core skills

## Demo

Watch the project in action:

[![Task Management API Demo](https://img.youtube.com/vi/wQtECsvBoXI/maxresdefault.jpg)](https://youtu.be/wQtECsvBoXI)

> Click the image above to watch the full demo on YouTube

## Claude Code Skills

Located in `.claude/skills/`, these skills extend Claude's capabilities for FastAPI development:

| Skill | Description |
|-------|-------------|
| **fastapi-project-builder** | Guides FastAPI project creation from beginner to professional level, including project structure, database integration, authentication, testing, and deployment patterns |
| **pytest-fastapi** | Testing FastAPI applications with pytest using Test-Driven Development (TDD), including fixtures, async testing, mocking, and coverage |
| **sqlmodel-neon-fastapi** | Building FastAPI applications with SQLModel ORM and NEON serverless PostgreSQL, including relationships, CRUD patterns, and pagination |
| **youtube-finance-scripts** | Generates YouTube scripts for personal finance content (demonstrates skill versatility) |

## Task Management API

Located in `hello-fastapi_task_management/`, this is a fully functional CRUD API built using the three core skills.

### Features

- Complete CRUD operations for tasks
- SQLModel ORM with separate models pattern (Base/Create/Public/Update)
- NEON PostgreSQL integration with connection pooling
- Filtering by completion status and priority
- Pagination with configurable limits
- Comprehensive test suite with 100% endpoint coverage
- In-memory SQLite for test isolation

### Tech Stack

- **Python 3.13+**
- **FastAPI** - Modern, fast web framework
- **SQLModel** - SQL databases with Python type hints
- **NEON PostgreSQL** - Serverless PostgreSQL database
- **Uvicorn** - ASGI server
- **pytest** - Testing framework
- **httpx** - Async HTTP client for testing

### Project Structure

```
hello-fastapi_task_management/
├── hello.py          # FastAPI application with CRUD endpoints
├── models.py         # SQLModel Task models (Base/Create/Public/Update)
├── database.py       # NEON PostgreSQL connection and session management
├── pyproject.toml    # Project dependencies
├── tests/
│   ├── conftest.py   # Pytest fixtures with test database setup
│   ├── test_hello.py # Root and health endpoint tests
│   └── test_tasks.py # Comprehensive CRUD endpoint tests
└── .env              # Database URL (not committed)
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Root endpoint - Hello World |
| `GET` | `/health` | Health check |
| `POST` | `/tasks/` | Create a new task |
| `GET` | `/tasks/` | List all tasks (with filtering & pagination) |
| `GET` | `/tasks/{task_id}` | Get a single task |
| `PATCH` | `/tasks/{task_id}` | Update a task (partial) |
| `DELETE` | `/tasks/{task_id}` | Delete a task |

### Task Schema

```python
{
    "id": 1,
    "title": "Complete project",
    "description": "Finish the API implementation",
    "completed": false,
    "priority": "high",  # low, medium, high
    "created_at": "2025-01-12T10:30:00Z"
}
```

### Query Parameters

- `offset` - Skip N tasks (default: 0)
- `limit` - Limit results (default: 100, max: 100)
- `completed` - Filter by completion status (true/false)
- `priority` - Filter by priority (low/medium/high)

## Getting Started

### Prerequisites

- Python 3.13+
- uv (recommended) or pip
- NEON PostgreSQL account (or any PostgreSQL database)

### Installation

```bash
cd hello-fastapi_task_management

# Create virtual environment and install dependencies
uv sync

# Or with pip
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

### Environment Setup

Create a `.env` file in `hello-fastapi_task_management/`:

```env
DATABASE_URL=postgresql://user:password@ep-xxx.region.aws.neon.tech/dbname?sslmode=require
```

### Running the API

```bash
cd hello-fastapi_task_management

# Development mode with auto-reload
fastapi dev hello.py

# Production mode
uvicorn hello:app --host 0.0.0.0 --port 8000
```

### API Documentation

Once running, access the interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Testing

The test suite uses in-memory SQLite for complete isolation:

```bash
cd hello-fastapi_task_management

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_tasks.py -v
```

### Test Coverage

The test suite includes 30+ tests covering:
- Task creation with all field combinations
- List operations with pagination and filtering
- Single task retrieval
- Partial updates
- Deletion
- Input validation (422 responses)
- Not found handling (404 responses)

## Development Workflow

This project was built using Claude Code with custom skills:

1. **Project Setup** - Used `fastapi-project-builder` to scaffold the project structure
2. **Database Models** - Used `sqlmodel-neon-fastapi` to create Task models with proper inheritance
3. **Testing** - Used `pytest-fastapi` for TDD approach with comprehensive test coverage

### Using the Skills

To use these skills in Claude Code:

```
# Build a new FastAPI feature
/fastapi-project-builder

# Add tests for endpoints
/pytest-fastapi

# Set up database models
/sqlmodel-neon-fastapi
```

## Dependencies

### Production
- fastapi >= 0.128.0
- uvicorn >= 0.40.0
- sqlmodel >= 0.0.22
- psycopg2-binary >= 2.9.9
- python-dotenv >= 1.0.0

### Development
- httpx >= 0.28.1
- pytest >= 9.0.2
- pytest-cov >= 7.0.0

## License

MIT

## Acknowledgments

Built with [Claude Code](https://claude.ai/code) using AI-assisted development patterns.
