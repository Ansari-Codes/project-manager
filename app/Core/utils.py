from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt

from app.Core.config import security_settings
from app.Core.exceptions import InvalidTokenError as AppInvalidTokenError


def generate_jwt_token(
    data: dict,
    expiry: timedelta = timedelta(days=1),
) -> str:
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + expiry
    payload["jti"] = str(uuid4())

    return jwt.encode(
        payload,
        security_settings.JWT_SECRET,
        algorithm=security_settings.JWT_ALGORITHM,
    )


def parse_jwt_token(jwt_token: str) -> dict:
    if not isinstance(jwt_token, str) or not jwt_token:
        raise AppInvalidTokenError()

    try:
        token_data = jwt.decode(
            jwt_token,
            security_settings.JWT_SECRET,
            algorithms=[security_settings.JWT_ALGORITHM],
            options={"require": ["exp"]},
        )
    except jwt.InvalidTokenError:
        raise AppInvalidTokenError() from None

    if not isinstance(token_data, dict):
        raise AppInvalidTokenError()

    return token_data
