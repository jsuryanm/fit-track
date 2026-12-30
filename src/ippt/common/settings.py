"""Runtime settings, read from environment variables prefixed IPPT_ (or a .env file)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="IPPT_", env_file=".env", extra="ignore")

    database_url: str = ""  # Postgres only; empty fails at first use (see ippt.db.session)
    cognito_region: str = "ap-southeast-1"
    cognito_user_pool_id: str = ""
    cognito_client_id: str = ""
    clips_bucket: str = ""
    models_bucket: str = ""
    models_dir: str = "models"


@lru_cache
def get_settings() -> Settings:
    return Settings()
