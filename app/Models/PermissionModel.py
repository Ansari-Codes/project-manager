from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlmodel import Relationship, SQLModel, Field

from app.Models.RolePermRelation import RolePermissions

if TYPE_CHECKING:
    from app.Models import Role


class Permission(SQLModel, table=True):
    __tablename__ = "permissions"  # type: ignore

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    name: str = Field(unique=True, index=True)

    description: str | None = None

    roles: list["Role"] = Relationship(
        back_populates="permissions",
        link_model=RolePermissions,
        sa_relationship_kwargs={"lazy": "selectin"},
    )
