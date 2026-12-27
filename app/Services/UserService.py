from datetime import datetime, timezone
from uuid import UUID

import bcrypt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.Core.constants import ADMIN_ROLE_NAME
from app.Core.exceptions import (
    AccountNotApprovedError,
    AccountStatusError,
    CantCreateUser,
    NoPermissionError,
    RoleNotFoundError,
    UserAlreadyApprovedError,
    UserAlreadySuspendedError,
    UserNotFoundError,
)
from app.Models import User
from app.Models.UserModel import UserStatus
from app.Schemas import Perm
from app.Schemas.UserSchemas import UserCreate
from app.Services._base import BaseService
from app.Services.RoleService import RoleService


class UserService(BaseService[User]):
    update_fields = frozenset({"username"})

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)
        self.roles = RoleService(session)

    async def get(self, id: UUID) -> User:
        user = await super().get(id)
        if not user:
            raise UserNotFoundError(id=id)
        return user

    def check_permission(
        self,
        user: User,
        permission: str,
    ) -> None:
        if not any(p.name == permission for p in user.role.permissions):
            raise NoPermissionError(action=permission)

    async def create_user(
        self,
        main: User,
        user: UserCreate,
    ) -> User:
        self.check_permission(main, Perm.user.create)

        if main.status != UserStatus.ACTIVE:
            raise AccountStatusError(status_name=main.status.value)

        if not main.is_approved:
            raise AccountNotApprovedError()

        role = await self.roles.get(user.role_id)

        if role is None:
            raise RoleNotFoundError(id=user.role_id)

        if role.name == ADMIN_ROLE_NAME:
            raise CantCreateUser(reason="Cannot create another administrator.")
        if role.name != "user":
            self.check_permission(main, Perm.role.assign)

        added_user = await self.add(
            User(
                username=user.username,
                role_id=role.id,
                role=role,
                password_hash=bcrypt.hashpw(
                    user.password.encode(),
                    bcrypt.gensalt(),
                ).decode(),
            )
        )

        result = await self.session.execute(
            select(User)
            .where(User.id == added_user.id)
            .options(selectinload(User.role))
        )

        return result.scalar_one()

    async def suspend_user(
        self,
        main: User,
        user_id: UUID,
    ) -> User:
        self.check_permission(main, Perm.user.suspend)

        if main.status != UserStatus.ACTIVE:
            raise AccountStatusError(status_name=main.status.value)
        if not main.is_approved:
            raise AccountNotApprovedError()

        target = await self.get(user_id)

        if target.status == UserStatus.SUSPENDED:
            raise UserAlreadySuspendedError()

        if target.status != UserStatus.ACTIVE:
            raise AccountStatusError(status_name=target.status.value)

        if not target.is_approved:
            raise AccountNotApprovedError()

        target.status = UserStatus.SUSPENDED

        await self.session.flush()
        return target

    async def approve_user(
        self,
        main: User,
        user_id: UUID,
    ) -> User:
        self.check_permission(main, Perm.user.approve)

        if main.status != UserStatus.ACTIVE:
            raise AccountStatusError(status_name=main.status.value)
        if not main.is_approved:
            raise AccountNotApprovedError()

        target = await self.get(user_id)

        if main.id == target.id:
            raise NoPermissionError(action=Perm.user.approve)

        if target.is_approved:
            raise UserAlreadyApprovedError()

        if target.status != UserStatus.PENDING:
            raise AccountStatusError(status_name=target.status.value)

        target.status = UserStatus.ACTIVE
        target.is_approved = True
        target.approved_by = main.id
        target.approved_at = datetime.now(timezone.utc)

        await self.session.flush()
        return target
