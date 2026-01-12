"""Database connection and session management for NEON PostgreSQL."""

import os

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
) if DATABASE_URL else None


def get_session():
    """Yield a database session for dependency injection."""
    if engine is None:
        raise RuntimeError("DATABASE_URL environment variable not set")
    with Session(engine) as session:
        yield session


def create_db_and_tables():
    """Create all tables in the database."""
    if engine is None:
        raise RuntimeError("DATABASE_URL environment variable not set")
    SQLModel.metadata.create_all(engine)
