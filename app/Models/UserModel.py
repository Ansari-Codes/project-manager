from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, Enum as SAEnum
from sqlmodel import Relationship, SQLModel, Field

from app.Core.constants import ADMIN_ROLE_NAME

if TYPE_CHECKING:
    from app.Models import Role
    from app.Models import Contact


class UserStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore
    __table_args__ = (
        CheckConstraint(
            "(status = 'pending' AND is_approved = false) OR "
            "(status IN ('active', 'suspended') AND is_approved = true)",
            name="ck_users_status_approval",
        ),
    )

    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
    )

    username: str = Field(
        max_length=50,
        unique=True,
        index=True,
    )

    password_hash: str = Field(
        max_length=255,
    )

    role_id: UUID = Field(foreign_key="roles.id", index=True)

    is_approved: bool = Field(default=False)

    approved_by: UUID | None = Field(
        default=None,
        foreign_key="users.id",
        ondelete="RESTRICT",
    )

    approved_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
    )

    status: UserStatus = Field(
        default=UserStatus.PENDING,
        sa_type=SAEnum(
            UserStatus,
            name="user_status",
            values_callable=lambda enum: [item.value for item in enum],
        ),
    )

    role: "Role" = Relationship(
        back_populates="users",
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    contacts: list["Contact"] = Relationship(
        back_populates="user",
        sa_relationship_kwargs={"lazy": "selectin"}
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

    @property
    def is_admin(self):
        return self.role.name == ADMIN_ROLE_NAME
