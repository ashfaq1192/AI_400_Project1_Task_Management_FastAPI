"""
SQLModel models template for FastAPI applications.

This template demonstrates:
- Base/Create/Public/Update model pattern
- Relationships (1:1, 1:N, N:N)
- Timestamps mixin
- Soft delete pattern

Copy and adapt for your specific domain.
"""

from datetime import datetime
from sqlmodel import Field, Relationship, SQLModel


# ============================================================
# Mixins
# ============================================================

class TimestampMixin(SQLModel):
    """Add created_at and updated_at to any model."""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class SoftDeleteMixin(SQLModel):
    """Add soft delete support to any model."""
    deleted_at: datetime | None = Field(default=None, index=True)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None


# ============================================================
# Link Tables (for N:N relationships)
# ============================================================

class HeroTeamLink(SQLModel, table=True):
    """Link table for Hero <-> Team many-to-many relationship."""
    hero_id: int = Field(foreign_key="hero.id", primary_key=True)
    team_id: int = Field(foreign_key="team.id", primary_key=True)


# ============================================================
# Team Models
# ============================================================

class TeamBase(SQLModel):
    """Shared fields for Team."""
    name: str = Field(index=True)
    headquarters: str | None = None


class Team(TeamBase, TimestampMixin, table=True):
    """Database table model for Team."""
    id: int | None = Field(default=None, primary_key=True)

    # Relationships
    heroes: list["Hero"] = Relationship(
        back_populates="teams",
        link_model=HeroTeamLink,
    )


class TeamCreate(TeamBase):
    """Schema for creating a Team."""
    pass


class TeamPublic(TeamBase):
    """Schema for Team API responses."""
    id: int


class TeamUpdate(SQLModel):
    """Schema for updating a Team (all fields optional)."""
    name: str | None = None
    headquarters: str | None = None


# ============================================================
# Hero Models
# ============================================================

class HeroBase(SQLModel):
    """Shared fields for Hero."""
    name: str = Field(index=True)
    secret_name: str
    age: int | None = None


class Hero(HeroBase, TimestampMixin, table=True):
    """Database table model for Hero."""
    id: int | None = Field(default=None, primary_key=True)

    # Relationships
    teams: list[Team] = Relationship(
        back_populates="heroes",
        link_model=HeroTeamLink,
    )


class HeroCreate(HeroBase):
    """Schema for creating a Hero."""
    pass


class HeroPublic(HeroBase):
    """Schema for Hero API responses."""
    id: int


class HeroPublicWithTeams(HeroPublic):
    """Schema for Hero with nested teams."""
    teams: list[TeamPublic] = []


class HeroUpdate(SQLModel):
    """Schema for updating a Hero (all fields optional)."""
    name: str | None = None
    secret_name: str | None = None
    age: int | None = None


# ============================================================
# Example: One-to-One Relationship
# ============================================================

class UserBase(SQLModel):
    """Shared fields for User."""
    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)


class User(UserBase, TimestampMixin, table=True):
    """Database table model for User."""
    id: int | None = Field(default=None, primary_key=True)
    hashed_password: str

    # One-to-one with Profile
    profile: "Profile" = Relationship(back_populates="user")


class Profile(SQLModel, table=True):
    """User profile - one-to-one with User."""
    id: int | None = Field(default=None, primary_key=True)
    bio: str | None = None
    avatar_url: str | None = None

    # Foreign key with unique constraint for 1:1
    user_id: int = Field(foreign_key="user.id", unique=True)
    user: User = Relationship(back_populates="profile")


# ============================================================
# Example: Self-Referential Relationship
# ============================================================

class Category(SQLModel, table=True):
    """Category with parent/children (tree structure)."""
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)

    parent_id: int | None = Field(default=None, foreign_key="category.id")
    parent: "Category" | None = Relationship(
        back_populates="children",
        sa_relationship_kwargs={"remote_side": "Category.id"},
    )
    children: list["Category"] = Relationship(back_populates="parent")
