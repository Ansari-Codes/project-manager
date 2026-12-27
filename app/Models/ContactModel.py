from datetime import datetime, timezone
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlmodel import DateTime, Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.Models import User


class ContactType(str, Enum):
    email = "Email"
    phone = "Phone"

class Contact(SQLModel, table=True):
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
    )
    user_id: UUID = Field(index=True, foreign_key="users.id")
    
    value: str
    type: ContactType
    is_verified: bool = Field(default=False)

    user: "User" = Relationship(
        back_populates="contacts",
        sa_relationship_kwargs={"lazy": "selectin"}
    )

    verified_at: datetime | None = Field(
        default=None,
        sa_type=DateTime(timezone=True),
        sa_column_kwargs={
            "onupdate": lambda: datetime.now(timezone.utc),
            "nullable": True,
        },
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
