from uuid import UUID

from fastapi import APIRouter

from app.API.dependencies.AuthDeps import FunctionalUserDep
from app.API.dependencies.ServiceDeps import UserServiceDep
from app.Core.exceptions import NoPermissionError
from app.Schemas.UserSchemas import UserCreate, UserRead


user_router = APIRouter(prefix="/user", tags=["USERS"])


@user_router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: UUID,
    user: FunctionalUserDep,
    user_service: UserServiceDep,
):
    if user_id != user.id and not user.is_admin:
        raise NoPermissionError(action="user.read")
    return await user_service.get(user_id)

@user_router.post("/", response_model=UserRead)
async def create_user(
    user: UserCreate, admin: FunctionalUserDep, user_service: UserServiceDep
):
    return await user_service.create_user(admin, user)

@user_router.post("/approve/{user_id}", response_model=UserRead)
async def approve_user(
    user_id: UUID, admin: FunctionalUserDep, user_service: UserServiceDep
):
    return await user_service.approve_user(admin, user_id)
