from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

from app.Core.constants import ADMIN_ROLE_NAME
from app.Core.exceptions import (
    AccountNotApprovedError,
    AccountStatusError,
    InvalidOperationError,
    NotAdminError,
)
from app.Models.UserModel import User, UserStatus

from .ServiceDeps import AuthServiceDep

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/token",
)

async def get_auth_token(token: Annotated[str, Depends(oauth2_scheme)]):
    return token


async def get_user(
    token: "AuthTokenDep",
    auth_service: AuthServiceDep,
) -> User:
    return await auth_service.verify_token(token)


async def get_super_admin(
    user: "UserDep",
) -> User:
    if user.role.name != ADMIN_ROLE_NAME:
        raise NotAdminError()

    if user.status != UserStatus.ACTIVE:
        raise AccountStatusError(
            status_name=user.status.value
        )

    if not user.is_approved:
        raise AccountNotApprovedError()

    return user

async def get_active_user(
    user: "UserDep",
) -> User:
    if user.status != UserStatus.ACTIVE:
        raise AccountStatusError(status_name=user.status.value)

    return user


async def get_approved_user(
    user: "UserDep",
) -> User:
    if not user.is_approved:
        raise AccountNotApprovedError()

    return user


async def get_suspended_user(
    user: "UserDep",
) -> User:
    if user.status != UserStatus.SUSPENDED:
        raise InvalidOperationError(reason="User is not suspended.")

    return user


async def get_anomaly_user(
    user: "UserDep",
) -> User:
    is_anomaly = (not user.is_approved and user.status != UserStatus.PENDING) or (
        user.is_approved and user.status == UserStatus.PENDING
    )

    if not is_anomaly:
        raise InvalidOperationError(
            reason="User account has no detected status anomaly."
        )

    return user


async def get_functional_user(
    user: "UserDep",
) -> User:
    if user.status != UserStatus.ACTIVE:
        raise AccountStatusError(status_name=user.status.value)

    if not user.is_approved:
        raise AccountNotApprovedError()

    return user


# Reusable dependency annotations

AuthRequestFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]
AuthTokenDep = Annotated[str, Depends(get_auth_token)]
UserDep = Annotated[User, Depends(get_user)]
SuperAdminDep = Annotated[User, Depends(get_super_admin)]
ActiveUserDep = Annotated[User, Depends(get_active_user)]
ApprovedUserDep = Annotated[User, Depends(get_approved_user)]
SuspendedUserDep = Annotated[User, Depends(get_suspended_user)]
AnomalyUserDep = Annotated[User, Depends(get_anomaly_user)]
FunctionalUserDep = Annotated[User, Depends(get_functional_user)]
