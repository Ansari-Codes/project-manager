from datetime import datetime, timezone
from uuid import UUID

from sqlmodel import SQLModel, Field


class RolePermissions(SQLModel, table=True):
    __tablename__ = "role_permissions"  # type: ignore

    role_id: UUID = Field(
        foreign_key="roles.id",
        primary_key=True,
    )

    perm_id: UUID = Field(
        foreign_key="permissions.id",
        primary_key=True,
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
    )
