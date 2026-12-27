from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.Models.PermissionModel import Permission
from app.Models.RolePermRelation import RolePermissions
from app.Core.exceptions import PermissionNotFoundError, RoleByNameNotFoundError

from app.Models import Role
from app.Schemas import RoleCreate
from app.Services._base import BaseService
from app.Services.PermissionService import PermissionService


class RoleService(BaseService[Role]):
    update_fields = frozenset({"name", "description"})

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Role)
        self.permissions = PermissionService(session)

    async def get_role(self, name: str) -> Role:
        role = (
            await self.session.execute(select(Role).where(Role.name == name))
        ).scalar_one_or_none()
        if not role:
            raise RoleByNameNotFoundError(name=name)
        return role

    async def list_roles(self) -> list[Role]:
        roles = (
            await self.session.execute(select(Role))
        ).scalars().all()
        return list(roles)
    
    async def create_role(self, role: RoleCreate) -> Role:
        permissions = []

        for permission_id in role.permissions:
            permission = await self.permissions.get(permission_id)

            if permission is None:
                raise PermissionNotFoundError(id=permission_id)

            permissions.append(permission)

        role_obj = Role(
            name=role.name,
            description=role.description,
            permissions=permissions,
        )

        return await self.add(role_obj)

    async def add_permissions(self, role: Role, permission: Permission):
        self.session.add(RolePermissions(role_id=role.id, perm_id=permission.id))
        await self.session.flush()
        return role
