"""Runtime settings, read from environment variables prefixed IPPT_ (or a .env file)."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="IPPT_", env_file=".env", extra="ignore")

    database_url: str = ""  # Postgres only; empty fails at first use (see ippt.db.session)
    database_url_param: str = ""  # SSM SecureString name; wins over database_url when set (Lambda)
    cognito_region: str = "ap-southeast-1"
    cognito_user_pool_id: str = ""
    cognito_client_id: str = ""
    clips_bucket: str = ""
    models_bucket: str = ""
    models_dir: str = "models"


def resolve_database_url(settings: Settings, ssm) -> Settings:
    """Fill database_url from the SSM SecureString named by database_url_param, if any."""
    if not settings.database_url_param:
        return settings
    value = ssm.get_parameter(Name=settings.database_url_param, WithDecryption=True)["Parameter"]["Value"]
    return settings.model_copy(update={"database_url": value})


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.database_url_param:
        import boto3

        settings = resolve_database_url(settings, boto3.client("ssm", region_name=settings.cognito_region))
    return settings
