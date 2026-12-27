from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlmodel import SQLModel

from app.Core.constants import ADMIN_ROLE_DESCRIPTION, ADMIN_ROLE_NAME

if TYPE_CHECKING:
    from app.Schemas import CompactPermission

class BaseRole(SQLModel):
    id: UUID

    name: str
    description: str | None = None

    permissions: list["CompactPermission"]

    created_at: datetime
    updated_at: datetime

class CompactRole(SQLModel):
    id: UUID

    name: str
    description: str | None = None

    created_at: datetime


class AdminRole(BaseRole):
    name: str = ADMIN_ROLE_NAME
    description: str|None = ADMIN_ROLE_DESCRIPTION


class RoleCreate(SQLModel):
    name: str
    description: str | None = None
    permissions: set[UUID]
