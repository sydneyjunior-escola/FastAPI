from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "FastAPI App"
    debug: bool = False
    host: str = "0.0.0.0"
    port: int = 8000

    db_user: str
    db_password: str
    db_host: str
    db_port: int = 3306
    db_name: str
    """Caminho local para o ficheiro CA (ex.: ca.pem da Aiven). Vazio = sem SSL explícito."""
    db_ssl_ca: str | None = None

    @field_validator("db_ssl_ca", mode="before")
    @classmethod
    def empty_ssl_ca_to_none(cls, value: object) -> str | None:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return str(value).strip()


@lru_cache
def get_settings() -> Settings:
    return Settings()
