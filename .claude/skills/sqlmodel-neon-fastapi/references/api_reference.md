# SQLModel API Reference

## Core Classes

### SQLModel

Base class for all models. Combines SQLAlchemy ORM with Pydantic validation.

```python
from sqlmodel import SQLModel, Field

# Schema-only model (for validation/serialization)
class HeroBase(SQLModel):
    name: str
    age: int | None = None

# Table model (creates database table)
class Hero(HeroBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
```

### Field

Configure column behavior and validation.

```python
from sqlmodel import Field

class Example(SQLModel, table=True):
    # Primary key
    id: int | None = Field(default=None, primary_key=True)

    # Indexed column
    email: str = Field(index=True)

    # Unique constraint
    username: str = Field(unique=True)

    # Foreign key
    team_id: int | None = Field(default=None, foreign_key="team.id")

    # Nullable with default
    bio: str | None = Field(default=None)

    # String length constraint
    code: str = Field(max_length=10)

    # Custom column name
    created: datetime = Field(sa_column_kwargs={"name": "created_at"})
```

### Relationship

Define relationships between models.

```python
from sqlmodel import Relationship

class Team(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    # One-to-many
    heroes: list["Hero"] = Relationship(back_populates="team")

class Hero(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    team_id: int | None = Field(default=None, foreign_key="team.id")

    # Many-to-one
    team: Team | None = Relationship(back_populates="heroes")
```

## Session Operations

### Creating a Session

```python
from sqlmodel import Session, create_engine

engine = create_engine("postgresql://...")

# Context manager (recommended)
with Session(engine) as session:
    # operations
    session.commit()

# FastAPI dependency
def get_session():
    with Session(engine) as session:
        yield session
```

### CRUD Operations

```python
from sqlmodel import Session, select

# CREATE
hero = Hero(name="Spider-Man", age=25)
session.add(hero)
session.commit()
session.refresh(hero)  # Get generated id

# READ by primary key
hero = session.get(Hero, 1)

# READ with query
statement = select(Hero).where(Hero.name == "Spider-Man")
hero = session.exec(statement).first()

# READ all
heroes = session.exec(select(Hero)).all()

# UPDATE
hero.age = 26
session.add(hero)
session.commit()

# DELETE
session.delete(hero)
session.commit()
```

## Query Building

### Select Statement

```python
from sqlmodel import select

# Basic select
statement = select(Hero)

# With conditions
statement = select(Hero).where(Hero.age >= 18)

# Multiple conditions (AND)
statement = select(Hero).where(Hero.age >= 18, Hero.team_id == 1)

# OR conditions
from sqlalchemy import or_
statement = select(Hero).where(or_(Hero.age < 18, Hero.age > 65))

# LIKE / ILIKE
statement = select(Hero).where(Hero.name.ilike("%spider%"))

# IN
statement = select(Hero).where(Hero.team_id.in_([1, 2, 3]))

# IS NULL
statement = select(Hero).where(Hero.team_id == None)

# ORDER BY
statement = select(Hero).order_by(Hero.name)
statement = select(Hero).order_by(Hero.age.desc())

# LIMIT / OFFSET
statement = select(Hero).offset(10).limit(20)
```

### Executing Queries

```python
# Single result (or None)
result = session.exec(statement).first()

# Single result (raises if not found)
result = session.exec(statement).one()

# All results as list
results = session.exec(statement).all()

# Iterate
for hero in session.exec(statement):
    print(hero.name)
```

### Joins

```python
# Implicit join (via relationship)
statement = select(Hero, Team).where(Hero.team_id == Team.id)

# Explicit join
statement = select(Hero).join(Team)

# Left join
statement = select(Hero).join(Team, isouter=True)
```

## Model Methods

### Validation & Conversion

```python
# Create from dict
hero = Hero.model_validate({"name": "Batman", "age": 35})

# Create from another model
hero_db = Hero.model_validate(hero_create)

# To dict
data = hero.model_dump()

# To dict (exclude unset for PATCH)
data = hero_update.model_dump(exclude_unset=True)

# Update from dict
hero.sqlmodel_update({"age": 36})
```

## NEON-Specific

### Connection String

```
postgresql://[user]:[password]@[endpoint-id].neon.tech/[database]?sslmode=require
```

### Pooler Connection (High Traffic)

```
postgresql://[user]:[password]@[endpoint-id]-pooler.neon.tech/[database]?sslmode=require
```

### Engine Configuration

```python
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,     # Verify connections before use
    pool_recycle=300,       # Recycle connections every 5 minutes
    pool_size=5,            # Base pool size
    max_overflow=10,        # Extra connections if needed
    echo=False,             # Set True for SQL logging
)
```

### Handling Scale-to-Zero

NEON suspends inactive databases. Use these settings:

```python
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,          # Essential: verify connections
    connect_args={
        "connect_timeout": 10,   # Wait for cold start
    }
)
```

## Common Patterns

### Base/Create/Public/Update Pattern

```python
class HeroBase(SQLModel):
    name: str
    age: int | None = None

class Hero(HeroBase, table=True):
    id: int | None = Field(default=None, primary_key=True)

class HeroCreate(HeroBase):
    pass  # Same as base, explicit for API

class HeroPublic(HeroBase):
    id: int  # Include id in response

class HeroUpdate(SQLModel):
    name: str | None = None
    age: int | None = None
    # All optional for PATCH
```

### Nested Response Models

```python
class TeamPublic(SQLModel):
    id: int
    name: str

class HeroPublicWithTeam(HeroPublic):
    team: TeamPublic | None = None
```

### Timestamps

```python
from datetime import datetime

class TimestampMixin(SQLModel):
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

## Error Handling

```python
from sqlalchemy.exc import IntegrityError

try:
    session.add(hero)
    session.commit()
except IntegrityError:
    session.rollback()
    raise HTTPException(400, "Duplicate entry or constraint violation")
```
