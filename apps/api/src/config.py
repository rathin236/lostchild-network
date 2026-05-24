from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False, extra="ignore")

    database_url: str = "postgresql+psycopg://lostchild:lostchild@localhost:5432/lostchild"
    redis_url: str = "redis://localhost:6379/0"

    azure_ai_endpoint: str = ""
    azure_ai_api_key: str = ""
    azure_ai_api_version: str = "2024-10-21"
    azure_ai_deployment: str = "gpt-4o"

    app_env: str = "dev"
    log_level: str = "INFO"
    jwt_secret: str = "change-me-in-prod"
    allowed_origins: str = "http://localhost:5173"


@lru_cache
def get_settings() -> Settings:
    return Settings()
