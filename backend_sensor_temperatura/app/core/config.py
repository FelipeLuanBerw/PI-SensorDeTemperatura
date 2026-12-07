from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    secret_key: SecretStr = Field(min_length=32)
    database_url: str = "sqlite:///./app.db"
    access_token_minutos: int = 15
    refresh_token_dias: int = 7


@lru_cache
def get_settings() -> Settings:
    return Settings()
