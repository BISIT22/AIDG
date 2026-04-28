from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    yandex_api_key: str = ""
    yandex_folder_id: str = ""
    yandex_model_uri: str = ""
    generic_ai_api_key: str = ""
    generic_ai_base_url: str = ""
    generic_ai_model: str = ""
    admin_api_key: str = ""
    jwt_secret_key: str = "change-me-in-production"
    database_url: str = "sqlite:///runtime_storage/enterprise.sqlite3"
    redis_url: str = ""
    worker_mode: str = "background_tasks"
    ai_provider: str = "openai"
    max_file_size_mb: int = 10
    storage_dir: Path = Path("runtime_storage")
    session_ttl_minutes: int = 120
    rate_limit_requests: int = 30
    rate_limit_window_seconds: int = 60
    chart_row_limit: int = 5000
    ai_timeout_seconds: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings
