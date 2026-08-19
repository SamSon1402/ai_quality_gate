from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "postgresql://postgres:postgres@localhost:5432/oguste"
    aws_region: str = "eu-west-3"
    bedrock_model_id: str = "eu.mistral.mistral-large-2407-v1:0"
    default_eval_dataset: str = "real-estate-core-2400"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
