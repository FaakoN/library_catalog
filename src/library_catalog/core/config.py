from typing import Literal
from pydantic import Field, PostgresDsn, SecretStr
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Library Catalog"
    debug: bool = False
    database_url: PostgresDsn
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"
    write_api_key: SecretStr | None = None
    book_create_requests_per_minute: int = Field(default=10, gt=0)
    pool_size: int = 5
    cors_origins: list[str] = ["*"]
    openlibrary_base_url: str = "https://openlibrary.org"
    openlibrary_timeout: float = 10.0
    environment: Literal["development", "staging", "production"]

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
    )

@lru_cache()
def get_settings() -> Settings:
    return Settings()
settings = get_settings()

