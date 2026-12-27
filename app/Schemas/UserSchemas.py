from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlmodel import SQLModel, Field

from app.Models import UserStatus

if TYPE_CHECKING:
    from app.Schemas import CompactRole, AdminRole
    from app.Schemas import CompactContact

class BaseUser(SQLModel):
    id: UUID
    role: "CompactRole|AdminRole"

    username: str

    password_hash: str

    is_approved: bool = Field(default=False)
    status: UserStatus

    contacts: list["CompactContact"]

    created_at: datetime
    updated_at: datetime

class UserRead(SQLModel):
    id: UUID
    role: "CompactRole"

    username: str

    is_approved: bool
    status: UserStatus

    contacts: list["CompactContact"]

    created_at: datetime
    updated_at: datetime

class UserCreate(SQLModel):
    username: str
    password: str
    role_id: UUID

class SuperAdmin(BaseUser):
    role: "AdminRole"  # type: ignore
