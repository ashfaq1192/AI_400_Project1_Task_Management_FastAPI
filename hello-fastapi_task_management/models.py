"""Task model definitions using SQLModel separate models pattern."""

from datetime import datetime, timezone

from sqlmodel import Field, SQLModel


def utc_now() -> datetime:
    """Return current UTC time."""
    return datetime.now(timezone.utc)


class TaskBase(SQLModel):
    """Base model with shared task attributes."""

    title: str = Field(index=True)
    description: str | None = None
    completed: bool = False
    priority: str = "medium"


class Task(TaskBase, table=True):
    """Database table model for tasks."""

    id: int | None = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=utc_now)


class TaskCreate(TaskBase):
    """Schema for creating a new task."""

    pass


class TaskPublic(TaskBase):
    """Schema for task responses (public API)."""

    id: int
    created_at: datetime


class TaskUpdate(SQLModel):
    """Schema for updating a task (all fields optional)."""

    title: str | None = None
    description: str | None = None
    completed: bool | None = None
    priority: str | None = None
