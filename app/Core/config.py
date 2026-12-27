from pathlib import Path

from fastapi.templating import Jinja2Templates

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

# CONSTANTS
APP_DIR = Path(__file__).parent.parent
TEMPLATE_DIR = APP_DIR / "templates"
TEMPLATES = Jinja2Templates(TEMPLATE_DIR)

# CONFIGS
_base_config = SettingsConfigDict(
    env_file="./.env",
    env_ignore_empty=True,
    extra="ignore",
)


class AppSettings(BaseSettings):
    APP_NAME: str
    APP_DOMAIN: str
    APP_SECRET: str

    model_config = _base_config


class DatabaseSettings(BaseSettings):
    DB_SRVR: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    model_config = _base_config

    @property
    def DB_URL(self):
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.DB_USER,
            password=self.DB_PASS,
            host=self.DB_SRVR,
            port=self.DB_PORT,
            database=self.DB_NAME,
        )


class SecuritySettings(BaseSettings):
    JWT_ALGORITHM: str
    JWT_SECRET: str

    model_config = _base_config


class RedisSettings(BaseSettings):
    REDIS_SRVR: str
    REDIS_PORT: int

    model_config = _base_config


# class MailSettings(BaseSettings):

#     MAIL_USER: str
#     MAIL_PASS: str
#     MAIL_FROM: str
#     MAIL_PORT: int = 587
#     MAIL_SRVR: str
#     MAIL_STARTTLS: bool = True
#     MAIL_SSL_TLS: bool = False
#     MAIL_FROM_NAME: str = "Project Manager"

#     TEMPLATE_FOLDER: Path = TEMPLATE_DIR / "mails"

#     model_config = _base_config

app_settings = AppSettings()  # type: ignore
db_settings = DatabaseSettings()  # type: ignore
security_settings = SecuritySettings()  # type: ignore
redis_settings = RedisSettings()  # type: ignore
# mail_settings = MailSettings() # type: ignore
