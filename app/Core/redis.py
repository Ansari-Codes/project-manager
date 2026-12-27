import math
import time

from redis import Redis
from app.Core.config import redis_settings


class RedisClient:
    def __init__(self, db: int = 0) -> None:
        self._db = db
        self.client = Redis(
            host=redis_settings.REDIS_SRVR,
            port=redis_settings.REDIS_PORT,
            decode_responses=True,
            db=self._db,
            protocol=2
        )

    def set(
        self,
        key: str,
        value: str,
        expiry: int | None = None,
    ) -> bool:
        return bool(
            self.client.set(
                name=key,
                value=value,
                ex=expiry,
            )
        )

    def get(self, key: str):
        return self.client.get(key)

    def exists(self, key: str) -> bool:
        return bool(self.client.exists(key))

    def delete(self, key: str) -> int:
        return self.client.delete(key)

    def close(self) -> None:
        self.client.close()


class RedisToken:
    def __init__(self) -> None:
        self.client = RedisClient(db=0)

    def revoke(self, jti: str, expiry_stamp: float) -> bool:
        remaining = math.ceil(expiry_stamp - time.time())

        if remaining <= 0:
            return False

        return self.client.set(
            key=f"revoked:{jti}",
            value="invalid",
            expiry=remaining,
        )

    def is_revoked(self, jti: str) -> bool:
        return self.client.exists(f"revoked:{jti}")

class RedisVerification:
    EXPIRY_SECONDS = 600
    MAX_ATTEMPTS = 5
    RESEND_COOLDOWN_SECONDS = 60

    _CREATE_SCRIPT = """
    redis.call('SET', KEYS[1], ARGV[1], 'EX', ARGV[2])
    return 1
    """
    _VERIFY_SCRIPT = """
    local attempts = tonumber(redis.call('GET', KEYS[2]) or '0')
    local max_attempts = tonumber(ARGV[2])
    if attempts >= max_attempts then
        return -1
    end

    local stored = redis.call('GET', KEYS[1])
    if stored and stored == ARGV[1] then
        redis.call('DEL', KEYS[1], KEYS[2])
        return 1
    end

    attempts = redis.call('INCR', KEYS[2])
    if attempts == 1 then
        redis.call('EXPIRE', KEYS[2], tonumber(ARGV[3]))
    end
    if attempts >= max_attempts then
        redis.call('DEL', KEYS[1])
        return -1
    end
    return 0
    """
    _DELETE_IF_VALUE_SCRIPT = """
    if redis.call('GET', KEYS[1]) == ARGV[1] then
        return redis.call('DEL', KEYS[1])
    end
    return 0
    """

    def __init__(self) -> None:
        self.client = RedisClient(db=1)

    def create(
        self,
        contact_id: str,
        identifier: str,
    ) -> bool:
        return bool(
            self.client.client.eval(
                self._CREATE_SCRIPT,
                1,
                f"verification:{contact_id}",
                identifier,
                self.EXPIRY_SECONDS,
            )
        )

    def verify(
        self,
        contact_id: str,
        identifier: str,
    ) -> bool:
        return self.client.client.eval(
            self._VERIFY_SCRIPT,
            2,
            f"verification:{contact_id}",
            f"verification:attempts:{contact_id}",
            identifier,
            self.MAX_ATTEMPTS,
            self.EXPIRY_SECONDS,
        ) == 1

    def acquire_resend_cooldown(self, contact_id: str) -> bool:
        return bool(
            self.client.client.set(
                name=f"verification:cooldown:{contact_id}",
                value="1",
                ex=self.RESEND_COOLDOWN_SECONDS,
                nx=True,
            )
        )

    def delete_if_value(
        self,
        contact_id: str,
        expected_identifier: str,
    ) -> bool:
        return bool(
            self.client.client.eval(
                self._DELETE_IF_VALUE_SCRIPT,
                1,
                f"verification:{contact_id}",
                expected_identifier,
            )
        )

    def delete(self, contact_id: str) -> int:
        return self.client.delete(
            f"verification:{contact_id}"
        )

    def close(self) -> None:
        self.client.close()

redis_token_db = RedisToken()
redis_verif_db = RedisVerification()
