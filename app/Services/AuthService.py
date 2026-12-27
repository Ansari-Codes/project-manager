import math
from dataclasses import dataclass
from uuid import UUID

from bcrypt import checkpw
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.Core.utils import generate_jwt_token, parse_jwt_token
from app.Core.exceptions import (
    AuthError,
    InvalidTokenError,
    UserNotFoundError,
)
from app.Core.redis import RedisToken, redis_token_db
from app.Models.UserModel import User, UserStatus
from app.Services.UserService import UserService


@dataclass(frozen=True)
class _VerifiedToken:
    user: User
    jti: str
    expires_at: float


class AuthService:
    def __init__(
        self,
        session: AsyncSession,
        token_store: RedisToken | None = None,
    ) -> None:
        self.session = session
        self.user_service = UserService(session)
        self.token_store = token_store or redis_token_db

    async def get_token(
        self,
        username: str,
        password: str,
    ) -> str:
        result = await self.session.execute(
            select(User).where(User.username == username)
        )

        user = result.scalar_one_or_none()

        if user is None:
            raise AuthError(reason="Invalid username or password.")

        if not checkpw(
            password.encode(),
            user.password_hash.encode(),
        ):
            raise AuthError(reason="Invalid username or password.")

        if user.status != UserStatus.ACTIVE or not user.is_approved:
            raise AuthError(reason="Invalid username or password.")

        return generate_jwt_token(
            {
                "user": {
                    "id": str(user.id),
                }
            }
        )

    async def _verify_token(self, token_str: str) -> _VerifiedToken:
        token_data = parse_jwt_token(token_str)

        user_claim = token_data.get("user")
        jti_claim = token_data.get("jti")
        expiry_claim = token_data.get("exp")

        if (
            not isinstance(user_claim, dict)
            or not isinstance(user_claim.get("id"), str)
            or not isinstance(jti_claim, str)
            or not isinstance(expiry_claim, (int, float))
            or isinstance(expiry_claim, bool)
            or not math.isfinite(expiry_claim)
        ):
            raise InvalidTokenError()

        try:
            user_id = UUID(user_claim["id"])
            jti = str(UUID(jti_claim))
        except (ValueError, TypeError):
            raise InvalidTokenError() from None

        if self.token_store.is_revoked(jti):
            raise InvalidTokenError()

        try:
            user = await self.user_service.get(user_id)
        except UserNotFoundError:
            raise InvalidTokenError() from None

        return _VerifiedToken(
            user=user,
            jti=jti,
            expires_at=float(expiry_claim),
        )

    async def verify_token(self, token_str: str) -> User:
        return (await self._verify_token(token_str)).user

    async def invalidate_token(self, token_str: str) -> bool:
        verified = await self._verify_token(token_str)
        return self.token_store.revoke(verified.jti, verified.expires_at)
