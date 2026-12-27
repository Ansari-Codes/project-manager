from fastapi import APIRouter

from app.API.dependencies.ServiceDeps import AuthServiceDep
from app.API.dependencies.AuthDeps import AuthRequestFormDep, AuthTokenDep

auth_router = APIRouter(prefix="/auth", tags=["AUTH"])


@auth_router.post("/token")
async def generate_token(
    request_form: AuthRequestFormDep,
    auth_service: AuthServiceDep,
):
    token = await auth_service.get_token(request_form.username, request_form.password)
    return {"access_token": token, "token_type": "bearer"}


@auth_router.post("/invalidate")
async def invalidate_token(
    token: AuthTokenDep,
    auth_service: AuthServiceDep,
):
    await auth_service.invalidate_token(token)
    return {"details": "successfully revoked!"}
