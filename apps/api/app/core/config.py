from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="API_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "ProcureFlow API"
    environment: Literal["development", "test", "staging", "production"] = "development"
    api_prefix: str = "/api"
    secret_key: str = "procureflow-secret"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_minutes: int = 60 * 24 * 7
    database_url: str = "sqlite+aiosqlite:///./procureflow.db"
    sync_database_url: str = "sqlite:///./procureflow.db"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    auth_provider: Literal["local", "entra"] = "local"
    sap_mode: Literal["mock", "rest"] = "mock"
    sap_base_url: str | None = None
    azure_service_bus_namespace: str = "sb://mock-procureflow.servicebus.windows.net/"
    azure_key_vault_url: str = "https://mock-procureflow.vault.azure.net/"
    app_insights_connection_string: str | None = None
    seed_demo_data: bool = True
    auto_create_schema: bool = True
    rate_limit_per_minute: int = 120


@lru_cache
def get_settings() -> Settings:
    return Settings()

