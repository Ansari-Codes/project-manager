from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlmodel import SQLModel

from app.Models.ContactModel import ContactType

if TYPE_CHECKING:
    from app.Models.UserModel import User

class CompactContact(SQLModel):
    id: UUID
    user_id: UUID
    
    value: str
    type: ContactType
    
    is_verified: bool
    
    verified_at: datetime | None
    created_at: datetime
    updated_at: datetime

class ContactRead(CompactContact):
    user: "User"

class ContactCreate(SQLModel):
    user_id: UUID
    value: str
    type: ContactType

