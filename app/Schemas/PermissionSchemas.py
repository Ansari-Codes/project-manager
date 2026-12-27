from typing import TYPE_CHECKING
from uuid import UUID

from sqlmodel import SQLModel

if TYPE_CHECKING:
    from app.Schemas import CompactRole


class BasePermission(SQLModel):
    id: UUID

    name: str
    description: str | None = None

    roles: list["CompactRole"]


class CompactPermission(SQLModel):
    id: UUID
    name: str
    description: str | None = None


class Perm:
    class user:
        create = "user.create"
        approve = "user.approve"
        suspend = "user.suspend"

    class role:
        create = "role.create"
        assign = "role.assign"
        delete = "role.delete"
