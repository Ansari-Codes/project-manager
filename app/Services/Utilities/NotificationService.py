from typing import Sequence

from app.Core.templates import Template


class NotificationService:

    async def send_email(
        self,
        recipient: Sequence[str],
        template: Template,
        subject: str,
    ) -> None:
        print(template.context)

    async def send_sms(
        self,
        recipient: Sequence[str],
        template: Template,
    ) -> None:
        print(template.context)
