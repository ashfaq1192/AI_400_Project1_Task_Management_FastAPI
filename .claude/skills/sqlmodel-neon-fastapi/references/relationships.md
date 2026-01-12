# SQLModel Relationship Patterns

## Table of Contents
1. [One-to-One](#one-to-one)
2. [One-to-Many](#one-to-many)
3. [Many-to-Many](#many-to-many)
4. [Self-Referential](#self-referential)
5. [Relationship Loading](#relationship-loading)
6. [Common Issues](#common-issues)

## One-to-One

```python
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)

    profile: "Profile" = Relationship(back_populates="user")

class Profile(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    bio: str | None = None

    user_id: int = Field(foreign_key="user.id", unique=True)
    user: User = Relationship(back_populates="profile")
```

Key: Use `unique=True` on foreign key for true 1:1.

## One-to-Many

### Parent Side (One)
```python
class Author(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    books: list["Book"] = Relationship(back_populates="author")
```

### Child Side (Many)
```python
class Book(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str

    author_id: int = Field(foreign_key="author.id")
    author: Author = Relationship(back_populates="books")
```

### Optional Relationship (Nullable FK)
```python
class Book(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str

    author_id: int | None = Field(default=None, foreign_key="author.id")
    author: Author | None = Relationship(back_populates="books")
```

## Many-to-Many

### Link Table
```python
class BookAuthorLink(SQLModel, table=True):
    book_id: int = Field(foreign_key="book.id", primary_key=True)
    author_id: int = Field(foreign_key="author.id", primary_key=True)
```

### Both Sides
```python
class Book(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str

    authors: list["Author"] = Relationship(
        back_populates="books",
        link_model=BookAuthorLink
    )

class Author(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    books: list["Book"] = Relationship(
        back_populates="authors",
        link_model=BookAuthorLink
    )
```

### Link Table with Extra Fields
```python
class Enrollment(SQLModel, table=True):
    student_id: int = Field(foreign_key="student.id", primary_key=True)
    course_id: int = Field(foreign_key="course.id", primary_key=True)
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    grade: float | None = None
```

Access extra fields via direct query on link table.

## Self-Referential

### Employee/Manager
```python
class Employee(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    manager_id: int | None = Field(default=None, foreign_key="employee.id")
    manager: "Employee" | None = Relationship(
        back_populates="reports",
        sa_relationship_kwargs={"remote_side": "Employee.id"}
    )
    reports: list["Employee"] = Relationship(back_populates="manager")
```

### Category Tree
```python
class Category(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str

    parent_id: int | None = Field(default=None, foreign_key="category.id")
    parent: "Category" | None = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Category.id"}
    )
    children: list["Category"] = Relationship(back_populates="parent")
```

## Relationship Loading

### Eager Loading (selectinload)
```python
from sqlmodel import select
from sqlalchemy.orm import selectinload

statement = select(Author).options(selectinload(Author.books))
authors = session.exec(statement).all()
# author.books already loaded, no extra queries
```

### Joined Loading
```python
from sqlalchemy.orm import joinedload

statement = select(Book).options(joinedload(Book.author))
books = session.exec(statement).all()
```

### Accessing Relationships
```python
# After query, access relationships
hero = session.get(Hero, 1)
team = hero.team  # Lazy loads team if not already loaded
```

## Common Issues

### Forward Reference Error
Use quotes for forward references:
```python
# Wrong
heroes: list[Hero] = Relationship(...)

# Correct
heroes: list["Hero"] = Relationship(...)
```

### Circular Import
Define all models in same file, or use:
```python
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .hero import Hero
```

### Missing back_populates
Always define on BOTH sides:
```python
# Team
heroes: list["Hero"] = Relationship(back_populates="team")

# Hero
team: Team | None = Relationship(back_populates="heroes")
```

### N+1 Query Problem
Use eager loading for collections:
```python
# Bad: N+1 queries
authors = session.exec(select(Author)).all()
for author in authors:
    print(author.books)  # Query per author!

# Good: 2 queries total
statement = select(Author).options(selectinload(Author.books))
authors = session.exec(statement).all()
for author in authors:
    print(author.books)  # Already loaded
```
