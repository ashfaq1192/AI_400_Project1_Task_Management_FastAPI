# Advanced CRUD Patterns

## Table of Contents
1. [Filtering & Search](#filtering--search)
2. [Pagination](#pagination)
3. [Sorting](#sorting)
4. [Nested CRUD](#nested-crud)
5. [Bulk Operations](#bulk-operations)
6. [Soft Delete](#soft-delete)

## Filtering & Search

### Query Parameters Filter

```python
from fastapi import Query
from sqlmodel import select

@app.get("/heroes/", response_model=list[HeroPublic])
def read_heroes(
    session: Session = Depends(get_session),
    name: str | None = None,
    age_min: int | None = None,
    age_max: int | None = None,
    team_id: int | None = None,
):
    statement = select(Hero)

    if name:
        statement = statement.where(Hero.name.ilike(f"%{name}%"))
    if age_min is not None:
        statement = statement.where(Hero.age >= age_min)
    if age_max is not None:
        statement = statement.where(Hero.age <= age_max)
    if team_id is not None:
        statement = statement.where(Hero.team_id == team_id)

    return session.exec(statement).all()
```

### Filter Schema Pattern

```python
from pydantic import BaseModel

class HeroFilter(BaseModel):
    name: str | None = None
    age_min: int | None = None
    age_max: int | None = None
    team_id: int | None = None

@app.get("/heroes/", response_model=list[HeroPublic])
def read_heroes(
    session: Session = Depends(get_session),
    filters: HeroFilter = Depends(),
):
    statement = select(Hero)

    if filters.name:
        statement = statement.where(Hero.name.ilike(f"%{filters.name}%"))
    if filters.age_min is not None:
        statement = statement.where(Hero.age >= filters.age_min)
    if filters.age_max is not None:
        statement = statement.where(Hero.age <= filters.age_max)
    if filters.team_id is not None:
        statement = statement.where(Hero.team_id == filters.team_id)

    return session.exec(statement).all()
```

### Full-Text Search

```python
from sqlalchemy import or_

@app.get("/heroes/search/")
def search_heroes(
    q: str,
    session: Session = Depends(get_session),
):
    statement = select(Hero).where(
        or_(
            Hero.name.ilike(f"%{q}%"),
            Hero.secret_name.ilike(f"%{q}%"),
        )
    )
    return session.exec(statement).all()
```

## Pagination

### Offset-Based Pagination

```python
from fastapi import Query

@app.get("/heroes/", response_model=list[HeroPublic])
def read_heroes(
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: int = Query(default=20, le=100),
):
    statement = select(Hero).offset(offset).limit(limit)
    return session.exec(statement).all()
```

### Paginated Response with Metadata

```python
from pydantic import BaseModel
from typing import Generic, TypeVar

T = TypeVar("T")

class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    offset: int
    limit: int
    has_more: bool

@app.get("/heroes/", response_model=PaginatedResponse[HeroPublic])
def read_heroes(
    session: Session = Depends(get_session),
    offset: int = 0,
    limit: int = Query(default=20, le=100),
):
    # Count total
    count_statement = select(func.count()).select_from(Hero)
    total = session.exec(count_statement).one()

    # Get items
    statement = select(Hero).offset(offset).limit(limit)
    items = session.exec(statement).all()

    return PaginatedResponse(
        items=items,
        total=total,
        offset=offset,
        limit=limit,
        has_more=offset + limit < total,
    )
```

### Cursor-Based Pagination (Better for Large Datasets)

```python
@app.get("/heroes/")
def read_heroes(
    session: Session = Depends(get_session),
    cursor: int | None = None,  # Last seen ID
    limit: int = Query(default=20, le=100),
):
    statement = select(Hero).order_by(Hero.id)

    if cursor:
        statement = statement.where(Hero.id > cursor)

    statement = statement.limit(limit)
    items = session.exec(statement).all()

    next_cursor = items[-1].id if items else None

    return {
        "items": items,
        "next_cursor": next_cursor,
    }
```

## Sorting

### Single Field Sort

```python
from enum import Enum

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

@app.get("/heroes/")
def read_heroes(
    session: Session = Depends(get_session),
    sort_by: str = "id",
    order: SortOrder = SortOrder.asc,
):
    column = getattr(Hero, sort_by, Hero.id)
    if order == SortOrder.desc:
        column = column.desc()

    statement = select(Hero).order_by(column)
    return session.exec(statement).all()
```

### Multi-Field Sort

```python
@app.get("/heroes/")
def read_heroes(
    session: Session = Depends(get_session),
    sort: str = "name,-age",  # Comma-separated, - for desc
):
    statement = select(Hero)

    for field in sort.split(","):
        desc = field.startswith("-")
        field_name = field.lstrip("-")
        column = getattr(Hero, field_name, None)
        if column is not None:
            statement = statement.order_by(column.desc() if desc else column)

    return session.exec(statement).all()
```

## Nested CRUD

### Create with Relationships

```python
class HeroCreateWithTeam(HeroCreate):
    team_name: str | None = None

@app.post("/heroes/", response_model=HeroPublicWithTeam)
def create_hero(
    hero: HeroCreateWithTeam,
    session: Session = Depends(get_session),
):
    team = None
    if hero.team_name:
        # Find or create team
        statement = select(Team).where(Team.name == hero.team_name)
        team = session.exec(statement).first()
        if not team:
            team = Team(name=hero.team_name)
            session.add(team)
            session.commit()
            session.refresh(team)

    db_hero = Hero(
        name=hero.name,
        secret_name=hero.secret_name,
        age=hero.age,
        team_id=team.id if team else None,
    )
    session.add(db_hero)
    session.commit()
    session.refresh(db_hero)
    return db_hero
```

### Read with Nested Data (Eager Loading)

```python
from sqlalchemy.orm import selectinload

@app.get("/teams/{team_id}", response_model=TeamPublicWithHeroes)
def read_team(team_id: int, session: Session = Depends(get_session)):
    statement = (
        select(Team)
        .where(Team.id == team_id)
        .options(selectinload(Team.heroes))
    )
    team = session.exec(statement).first()
    if not team:
        raise HTTPException(404, "Team not found")
    return team
```

### Update Relationships

```python
@app.patch("/heroes/{hero_id}/team")
def assign_team(
    hero_id: int,
    team_id: int,
    session: Session = Depends(get_session),
):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(404, "Hero not found")

    team = session.get(Team, team_id)
    if not team:
        raise HTTPException(404, "Team not found")

    hero.team_id = team_id
    session.add(hero)
    session.commit()
    session.refresh(hero)
    return hero
```

## Bulk Operations

### Bulk Create

```python
@app.post("/heroes/bulk", response_model=list[HeroPublic])
def create_heroes_bulk(
    heroes: list[HeroCreate],
    session: Session = Depends(get_session),
):
    db_heroes = [Hero.model_validate(h) for h in heroes]
    session.add_all(db_heroes)
    session.commit()

    for hero in db_heroes:
        session.refresh(hero)

    return db_heroes
```

### Bulk Update

```python
class BulkUpdate(BaseModel):
    ids: list[int]
    update: HeroUpdate

@app.patch("/heroes/bulk")
def update_heroes_bulk(
    data: BulkUpdate,
    session: Session = Depends(get_session),
):
    statement = select(Hero).where(Hero.id.in_(data.ids))
    heroes = session.exec(statement).all()

    update_data = data.update.model_dump(exclude_unset=True)
    for hero in heroes:
        hero.sqlmodel_update(update_data)
        session.add(hero)

    session.commit()
    return {"updated": len(heroes)}
```

### Bulk Delete

```python
@app.delete("/heroes/bulk")
def delete_heroes_bulk(
    ids: list[int],
    session: Session = Depends(get_session),
):
    statement = select(Hero).where(Hero.id.in_(ids))
    heroes = session.exec(statement).all()

    for hero in heroes:
        session.delete(hero)

    session.commit()
    return {"deleted": len(heroes)}
```

## Soft Delete

### Model with Soft Delete

```python
from datetime import datetime

class Hero(HeroBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    deleted_at: datetime | None = Field(default=None, index=True)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None
```

### Soft Delete Endpoint

```python
@app.delete("/heroes/{hero_id}")
def delete_hero(hero_id: int, session: Session = Depends(get_session)):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(404, "Hero not found")

    hero.deleted_at = datetime.utcnow()
    session.add(hero)
    session.commit()
    return {"status": "deleted"}
```

### Query Excluding Deleted

```python
@app.get("/heroes/", response_model=list[HeroPublic])
def read_heroes(
    session: Session = Depends(get_session),
    include_deleted: bool = False,
):
    statement = select(Hero)

    if not include_deleted:
        statement = statement.where(Hero.deleted_at == None)

    return session.exec(statement).all()
```

### Restore Soft-Deleted

```python
@app.post("/heroes/{hero_id}/restore")
def restore_hero(hero_id: int, session: Session = Depends(get_session)):
    hero = session.get(Hero, hero_id)
    if not hero:
        raise HTTPException(404, "Hero not found")

    hero.deleted_at = None
    session.add(hero)
    session.commit()
    return hero
```
