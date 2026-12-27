import secrets
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.Core.config import app_settings
from app.Core.exceptions import (
    EntityNotFoundError,
    InvalidOperationError,
    InvalidTokenError,
    NoPermissionError,
)
from app.Core.redis import redis_verif_db
from app.Core.templates import Templates
from app.Models.ContactModel import Contact, ContactType
from app.Schemas.ContactSchemas import ContactCreate
from app.Services import notification_service
from app.Services._base import BaseService

if TYPE_CHECKING:
    from app.Services.UserService import UserService


class ContactService(BaseService[Contact]):
    def __init__(
        self,
        session: AsyncSession,
        user_service: "UserService",
    ) -> None:
        super().__init__(session, Contact)
        self.user_service = user_service

    async def get_contacts_of_user(self, user_id: UUID) -> list[Contact]:
        result = await self.session.execute(
            select(Contact).where(Contact.user_id == user_id)
        )
        return list(result.scalars().all())

    async def add_contact(
        self,
        contact: ContactCreate,
        user_id: UUID,
    ) -> Contact:
        user = await self.user_service.get(user_id)

        return await self.add(
            Contact(
                user_id=user.id,
                value=contact.value,
                type=contact.type,
            )
        )

    async def request_verification(
        self,
        contact_id: UUID,
        *,
        user_id: UUID,
    ) -> Contact:
        contact = await self.get(contact_id)

        if contact is None:
            raise EntityNotFoundError(
                id=contact_id,
                entity="contact",
            )

        if contact.user_id != user_id:
            raise NoPermissionError(action="contact.verify")

        self._validate_contact_type(contact)

        if contact.is_verified:
            return contact

        await self._send_verification(contact)
        return contact

    async def verify_contact(
        self,
        contact_id: UUID,
        identifier: str,
    ) -> Contact:
        contact = await self.get(contact_id)

        if contact is None:
            raise EntityNotFoundError(
                id=contact_id,
                entity="contact",
            )

        self._validate_contact_type(contact)

        if contact.is_verified:
            return contact

        await self._validate_verification(contact, identifier)

        contact.is_verified = True
        contact.verified_at = datetime.now(timezone.utc)

        self.session.add(contact)
        await self.session.commit()
        await self.session.refresh(contact)

        await self._send_verified_notification(contact)
        return contact

    @staticmethod
    def _validate_contact_type(contact: Contact) -> None:
        if contact.type not in (ContactType.email, ContactType.phone):
            raise InvalidOperationError(
                reason=f"Unsupported contact type: {contact.type}."
            )

    async def _send_verification(self, contact: Contact) -> None:
        key = str(contact.id)

        if not redis_verif_db.acquire_resend_cooldown(key):
            raise InvalidOperationError(
                reason="A verification message was sent recently; try again in 60 seconds."
            )

        if contact.type == ContactType.email:
            identifier = secrets.token_urlsafe(32)

            verification_link = (
                f"{app_settings.APP_DOMAIN.rstrip('/')}"
                f"/contacts/verify"
                f"?contact_id={contact.id}&token={identifier}"
            )

            template = Templates.Email.verification.build(
                username=contact.user.username,
                verification_link=verification_link,
            )

        else:
            identifier = f"{secrets.randbelow(1_000_000):06d}"

            template = Templates.SMS.verification.build(
                otp=identifier,
            )

        redis_verif_db.create(key, identifier)

        try:
            if contact.type == ContactType.email:
                await notification_service.send_email(
                    [contact.value],
                    template,
                    subject="Verify your email",
                )
            else:
                await notification_service.send_sms(
                    [contact.value],
                    template,
                )
        except Exception:
            redis_verif_db.delete_if_value(key, identifier)
            raise

    async def _validate_verification(
        self,
        contact: Contact,
        identifier: str,
    ) -> None:
        if not redis_verif_db.verify(str(contact.id), identifier):
            raise InvalidTokenError()

    async def _send_verified_notification(self, contact: Contact) -> None:
        if contact.type == ContactType.email:
            await notification_service.send_email(
                [contact.value],
                Templates.Email.verified.build(
                    username=contact.user.username,
                    contact_value=contact.value,
                ),
                subject="Email verified",
            )

        elif contact.type == ContactType.phone:
            await notification_service.send_sms(
                [contact.value],
                Templates.SMS.verified.build(
                    username=contact.user.username,
                ),
            )
