from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import DateTime
from sqlmodel import Relationship, SQLModel, Field

from app.Models.RolePermRelation import RolePermissions

if TYPE_CHECKING:
    from app.Models import User
    from app.Models import Permission


class Role(SQLModel, table=True):
    __tablename__ = "roles"  # type: ignore

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    name: str = Field(unique=True, index=True)

    description: str | None = None

    users: list["User"] = Relationship(
        back_populates="role",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    permissions: list["Permission"] = Relationship(
        back_populates="roles",
        link_model=RolePermissions,
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={
            "onupdate": lambda: datetime.now(timezone.utc),
            "nullable": False,
        },
    )
