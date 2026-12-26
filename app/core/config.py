from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    database_url: str = "postgresql+asyncpg://falcoon:falcoon@localhost:5432/falcoon"
    migration_database_url: str | None = None
    worker_database_url: str | None = None
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "development-only-change-this-secret-before-deploying"
    access_token_minutes: int = Field(default=15, ge=1, le=60)
    refresh_token_days: int = Field(default=30, ge=1, le=90)
    cookie_secure: bool = False
    allowed_origins: list[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("jwt_secret")
    @classmethod
    def validate_jwt_secret(cls, value: str, info) -> str:
        if info.data.get("app_env") in {"staging", "production"} and len(value) < 32:
            raise ValueError("JWT_SECRET must contain at least 32 characters outside local")
        if info.data.get("app_env") in {"staging", "production"} and value.startswith(
            "development-only"
        ):
            raise ValueError("JWT_SECRET must be changed outside local")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
