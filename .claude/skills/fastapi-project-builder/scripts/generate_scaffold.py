#!/usr/bin/env python3
"""
FastAPI Project Scaffold Generator

This script generates a complete FastAPI project structure with all recommended
files and directories for production-ready applications.
"""

import os
import sys
from pathlib import Path
from typing import Dict


class ProjectScaffold:
    def __init__(self, project_name: str, project_path: str = "."):
        self.project_name = project_name
        self.project_path = Path(project_path)
        self.app_path = self.project_path / "app"

    def create_directory_structure(self):
        """Create the directory structure"""
        directories = [
            "app",
            "app/models",
            "app/routes",
            "tests"
        ]

        print(f"Creating project: {self.project_name}")
        print("=" * 60)

        for directory in directories:
            dir_path = self.project_path / directory
            dir_path.mkdir(parents=True, exist_ok=True)
            print(f"✓ Created directory: {directory}")

    def create_file(self, path: str, content: str):
        """Create a file with given content"""
        file_path = self.project_path / path
        file_path.write_text(content)
        print(f"✓ Created file: {path}")

    def generate_main_file(self):
        """Generate app/main.py"""
        content = '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import tasks

app = FastAPI(
    title=settings.API_TITLE,
    description="A professional FastAPI application",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router, prefix="/api/v1/tasks", tags=["tasks"])


@app.get("/")
async def root():
    return {"message": "Welcome to the API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
'''
        self.create_file("app/main.py", content)

    def generate_config_file(self):
        """Generate app/config.py"""
        content = '''from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    API_TITLE: str = "FastAPI Application"
    DEBUG: bool = False
    DATABASE_URL: str = "sqlite:///./app.db"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"


settings = Settings()
'''
        self.create_file("app/config.py", content)

    def generate_database_file(self):
        """Generate app/database.py"""
        content = '''from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Database dependency"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''
        self.create_file("app/database.py", content)

    def generate_schemas_file(self):
        """Generate app/models/schemas.py"""
        content = '''from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    status: str = Field(default="todo", pattern="^(todo|in_progress|done)$")
    priority: str = Field(default="medium", pattern="^(low|medium|high)$")


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(todo|in_progress|done)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high)$")


class Task(TaskBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
'''
        self.create_file("app/models/schemas.py", content)

    def generate_database_models(self):
        """Generate app/models/database.py"""
        content = '''from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime
from app.database import Base


class TaskDB(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(50), default="todo")
    priority = Column(String(50), default="medium")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
'''
        self.create_file("app/models/database.py", content)

    def generate_routes_file(self):
        """Generate app/routes/tasks.py"""
        content = '''from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from app.models.schemas import Task, TaskCreate, TaskUpdate
from app.models.database import TaskDB
from app.database import get_db

router = APIRouter()


@router.get("/", response_model=List[Task])
async def list_tasks(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: str = Query(None),
    db: Session = Depends(get_db)
):
    """List all tasks with pagination"""
    query = db.query(TaskDB)
    if status:
        query = query.filter(TaskDB.status == status)
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=Task)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task"""
    db_task = TaskDB(**task.dict())
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@router.get("/{task_id}", response_model=Task)
async def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a task by ID"""
    task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.put("/{task_id}", response_model=Task)
async def update_task(task_id: int, task: TaskUpdate, db: Session = Depends(get_db)):
    """Update a task"""
    db_task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)

    db.commit()
    db.refresh(db_task)
    return db_task


@router.delete("/{task_id}", status_code=204)
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task"""
    db_task = db.query(TaskDB).filter(TaskDB.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()
'''
        self.create_file("app/routes/tasks.py", content)

    def generate_init_files(self):
        """Generate __init__.py files"""
        init_files = [
            "app/__init__.py",
            "app/models/__init__.py",
            "app/routes/__init__.py",
            "tests/__init__.py"
        ]

        for init_file in init_files:
            self.create_file(init_file, "")

    def generate_test_file(self):
        """Generate tests/test_api.py"""
        content = '''import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Use in-memory SQLite for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_task():
    response = client.post(
        "/api/v1/tasks/",
        json={"title": "Test task", "description": "Test description"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Test task"
    assert "id" in data


def test_list_tasks():
    response = client.get("/api/v1/tasks/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
'''
        self.create_file("tests/test_api.py", content)

    def generate_requirements_file(self):
        """Generate requirements.txt"""
        content = '''fastapi==0.109.0
uvicorn[standard]==0.27.0
sqlalchemy==2.0.23
pydantic==2.5.0
pydantic-settings==2.1.0
python-multipart==0.0.6
pytest==7.4.3
httpx==0.25.2
'''
        self.create_file("requirements.txt", content)

    def generate_pyproject_file(self):
        """Generate pyproject.toml"""
        content = f'''[project]
name = "{self.project_name}"
version = "1.0.0"
description = "A FastAPI application"
requires-python = ">=3.9"

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]

[tool.black]
line-length = 100
target-version = ['py39']

[tool.ruff]
line-length = 100
target-version = "py39"
'''
        self.create_file("pyproject.toml", content)

    def generate_gitignore(self):
        """Generate .gitignore"""
        content = '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment
.env
.venv

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# Database
*.db
*.sqlite
*.sqlite3

# Testing
.pytest_cache/
.coverage
htmlcov/

# OS
.DS_Store
Thumbs.db
'''
        self.create_file(".gitignore", content)

    def generate_env_example(self):
        """Generate .env.example"""
        content = '''# Application Settings
API_TITLE=FastAPI Application
DEBUG=False

# Database
DATABASE_URL=sqlite:///./app.db

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=["http://localhost:3000"]
'''
        self.create_file(".env.example", content)

    def generate_readme(self):
        """Generate README.md"""
        content = f'''# {self.project_name}

A FastAPI application built with best practices.

## Features

- RESTful API endpoints
- Database integration with SQLAlchemy
- Pydantic models for validation
- Automatic API documentation
- Comprehensive testing setup

## Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

## Running the Application

```bash
# Development mode with auto-reload
fastapi dev app/main.py

# Or using uvicorn directly
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html
```

## Project Structure

```
{self.project_name}/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py       # Pydantic models
│   │   └── database.py      # SQLAlchemy models
│   └── routes/
│       ├── __init__.py
│       └── tasks.py         # API routes
├── tests/
│   ├── __init__.py
│   └── test_api.py          # API tests
├── requirements.txt
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```

## Development

### Code Formatting

```bash
black app/ tests/
```

### Linting

```bash
ruff check app/ tests/
```

### Database Migrations

```bash
# Create tables
python -c "from app.database import Base, engine; Base.metadata.create_all(bind=engine)"
```

## Deployment

See deployment documentation for deploying to production.

## License

MIT
'''
        self.create_file("README.md", content)

    def generate_all(self):
        """Generate complete project scaffold"""
        try:
            self.create_directory_structure()
            self.generate_init_files()
            self.generate_main_file()
            self.generate_config_file()
            self.generate_database_file()
            self.generate_schemas_file()
            self.generate_database_models()
            self.generate_routes_file()
            self.generate_test_file()
            self.generate_requirements_file()
            self.generate_pyproject_file()
            self.generate_gitignore()
            self.generate_env_example()
            self.generate_readme()

            print("=" * 60)
            print(f"✅ Project '{self.project_name}' created successfully!")
            print("\nNext steps:")
            print("  1. cd into the project directory")
            print("  2. Create virtual environment: python -m venv venv")
            print("  3. Activate it: source venv/bin/activate (or venv\\Scripts\\activate on Windows)")
            print("  4. Install dependencies: pip install -r requirements.txt")
            print("  5. Copy .env.example to .env and configure")
            print("  6. Run the app: fastapi dev app/main.py")
            print("=" * 60)

        except Exception as e:
            print(f"\n❌ Error generating project: {str(e)}")
            sys.exit(1)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python generate_scaffold.py <project_name> [project_path]")
        print("\nExample:")
        print("  python generate_scaffold.py my-api")
        print("  python generate_scaffold.py my-api ./projects")
        sys.exit(1)

    project_name = sys.argv[1]
    project_path = sys.argv[2] if len(sys.argv) > 2 else "."

    scaffold = ProjectScaffold(project_name, project_path)
    scaffold.generate_all()


if __name__ == "__main__":
    main()
