from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.API.routes.PermissionRoute import perm_router
from app.API.routes.RoleRoutes import role_router
from app.API.routes.AuthRoutes import auth_router
from app.API.routes.UserRoutes import user_router
from app.API.routes.ContactRoutes import cont_router
from app.Core.exceptions import AppError

from scalar_fastapi import get_scalar_api_reference

app = FastAPI(title="Project Manager", docs_url=None, redoc_url=None)

app.include_router(user_router)
app.include_router(role_router)
app.include_router(perm_router)
app.include_router(cont_router)
app.include_router(auth_router)


@app.exception_handler(AppError)
async def handle_app_error(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.details},
    )


@app.get("/docs", include_in_schema=False)
def scalar_docs():
    return get_scalar_api_reference(openapi_url=app.openapi_url)
