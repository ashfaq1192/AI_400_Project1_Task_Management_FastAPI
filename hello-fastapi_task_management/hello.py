"""Task Management API with FastAPI, SQLModel, and NEON PostgreSQL."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Session, select

from database import create_db_and_tables, get_session
from models import Task, TaskCreate, TaskPublic, TaskUpdate


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables on startup."""
    try:
        create_db_and_tables()
    except RuntimeError:
        pass
    yield


app = FastAPI(
    title="Task Management API",
    description="A complete CRUD API for task management",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def hello():
    """Root endpoint."""
    return {"message": "Hello, World!"}


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}


# ============================================================
# Task CRUD Endpoints
# ============================================================


@app.post("/tasks/", response_model=TaskPublic, status_code=201)
def create_task(task: TaskCreate, session: Session = Depends(get_session)):
    """Create a new task."""
    db_task = Task.model_validate(task)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.get("/tasks/", response_model=list[TaskPublic])
def read_tasks(
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: int = Query(default=100, le=100),
    completed: bool | None = None,
    priority: str | None = None,
):
    """List all tasks with optional filtering and pagination."""
    statement = select(Task)

    if completed is not None:
        statement = statement.where(Task.completed == completed)
    if priority is not None:
        statement = statement.where(Task.priority == priority)

    statement = statement.offset(offset).limit(limit)
    tasks = session.exec(statement).all()
    return tasks


@app.get("/tasks/{task_id}", response_model=TaskPublic)
def read_task(task_id: int, session: Session = Depends(get_session)):
    """Get a single task by ID."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/tasks/{task_id}", response_model=TaskPublic)
def update_task(
    task_id: int,
    task: TaskUpdate,
    session: Session = Depends(get_session),
):
    """Update a task (partial update)."""
    db_task = session.get(Task, task_id)
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    task_data = task.model_dump(exclude_unset=True)
    db_task.sqlmodel_update(task_data)
    session.add(db_task)
    session.commit()
    session.refresh(db_task)
    return db_task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, session: Session = Depends(get_session)):
    """Delete a task."""
    task = session.get(Task, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(task)
    session.commit()
