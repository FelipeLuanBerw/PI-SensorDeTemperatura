from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    secret_key: SecretStr = Field(min_length=32)
    database_url: str = "sqlite:///./app.db"
    access_token_minutos: int = 15
    refresh_token_dias: int = 7

    device_api_key: SecretStr | None = Field(None, min_length=16)

    smtp_host: str | None = None
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: SecretStr | None = None
    smtp_from: str | None = None
    smtp_starttls: bool = True
    smtp_ssl: bool = False
    smtp_timeout: int = 10

    email_fuso: str = "America/Sao_Paulo"
    email_intervalo_minutos: int = Field(30, ge=0)


@lru_cache
def get_settings() -> Settings:
    return Settings()
