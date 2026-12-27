from typing import Any, Generic, TypeVar, cast
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import SQLModel

from app.Core.exceptions import InvalidOperationError


ModelType = TypeVar("ModelType", bound=SQLModel)


class BaseService(Generic[ModelType]):
    update_fields: frozenset[str] = frozenset()

    def __init__(
        self,
        session: AsyncSession,
        model: type[ModelType],
    ) -> None:
        self.session = session
        self.model: type[ModelType] = model

    async def get(self, id: UUID) -> ModelType | None:
        entity = await self.session.get(self.model, id)
        return cast(ModelType | None, entity)

    async def add(self, entity: ModelType) -> ModelType:
        self.session.add(entity)
        await self.session.flush()

        return entity

    async def update(
        self,
        id: UUID,
        updates: dict[str, Any],
    ) -> ModelType | None:
        invalid_fields = set(updates) - self.update_fields
        if invalid_fields:
            raise InvalidOperationError(
                reason=f"Fields cannot be updated: {', '.join(sorted(invalid_fields))}."
            )

        entity = await self.get(id)

        if entity is None:
            return None

        entity.sqlmodel_update(updates)
        await self.session.flush()

        return entity

    async def delete(self, id: UUID) -> bool:
        entity = await self.get(id)

        if entity is None:
            return False

        await self.session.delete(entity)
        await self.session.flush()
        return True
