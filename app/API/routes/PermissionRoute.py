from uuid import UUID

from fastapi import APIRouter

from app.API.dependencies.AuthDeps import FunctionalUserDep
from app.API.dependencies.ServiceDeps import PermissionServiceDep
from app.Schemas.PermissionSchemas import BasePermission, CompactPermission

perm_router = APIRouter(prefix="/permissions", tags=["PERMISSIONS"])


@perm_router.get("/{id}", response_model=BasePermission)
async def get_permission(
    id: UUID,
    _: FunctionalUserDep,
    perm_service: PermissionServiceDep,
):
    return await perm_service.get(id)

@perm_router.get("/", response_model=list[CompactPermission])
async def list_permissions(
    _: FunctionalUserDep,
    perm_service: PermissionServiceDep,
):
    return await perm_service.list_all()

