from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.Core.database import get_session
from app.Services.AuthService import AuthService
from app.Services.ContactService import ContactService
from app.Services.RoleService import RoleService
from app.Services.UserService import UserService
from app.Services.PermissionService import PermissionService

# SESSION DEP

SessionDep = Annotated[
    AsyncSession,
    Depends(get_session),
]

# SERVICE DEPs


def get_service(service):
    def get_the_service(session: SessionDep):
        return service(session)
    return get_the_service

def get_contact_service(session: SessionDep, user_service: "UserServiceDep"):
    return ContactService(session, user_service)

UserServiceDep = Annotated[UserService, Depends(get_service(UserService))]
AuthServiceDep = Annotated[AuthService, Depends(get_service(AuthService))]
RoleServiceDep = Annotated[RoleService, Depends(get_service(RoleService))]
PermissionServiceDep = Annotated[PermissionService, Depends(get_service(PermissionService))]
ContactServiceDep = Annotated[ContactService, Depends(get_contact_service)]
