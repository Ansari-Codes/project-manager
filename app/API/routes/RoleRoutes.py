from uuid import UUID

from fastapi import APIRouter

from app.API.dependencies.AuthDeps import FunctionalUserDep, SuperAdminDep
from app.API.dependencies.ServiceDeps import RoleServiceDep
from app.Schemas.RolesSchemas import RoleCreate, BaseRole, CompactRole

role_router = APIRouter(prefix="/roles", tags=["ROLES"])

@role_router.get("/{id}", response_model=BaseRole)
async def get_role(
    id: UUID,
    _: FunctionalUserDep,
    role_service: RoleServiceDep,
):
    return await role_service.get(id)

@role_router.get("/", response_model=list[CompactRole])
async def list_roles(
    _: FunctionalUserDep,
    role_service: RoleServiceDep,
):
    return await role_service.list_roles()

@role_router.post("/", response_model=CompactRole)
async def create_role(
    role: RoleCreate, admin: SuperAdminDep, role_service: RoleServiceDep
):
    return await role_service.create_role(role)
