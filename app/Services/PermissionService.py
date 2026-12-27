from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.Models import Permission
from app.Services._base import BaseService


class PermissionService(BaseService[Permission]):
    update_fields = frozenset({"name", "description"})

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Permission)

    async def list_all(self) -> list[Permission]:
        return list((await self.session.execute(
            select(Permission)
        )).scalars().all())
