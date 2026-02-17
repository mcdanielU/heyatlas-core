"""
Centralized configuration using Pydantic Settings.
Validates all required environment variables at startup.
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Environment
    environment: str = "development"
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql://heyatlas_user:heyatlas_dev_password@localhost:5432/heyatlas"

    # Redis
    redis_url: str = "redis://localhost:6379"

    # JWT Authentication
    jwt_secret: str = "dev-secret-change-in-production-abc123xyz"
    jwt_algorithm: str = "HS256"
    jwt_expiration_hours: int = 24

    # Service URLs (for gateway)
    trip_service_url: str = "http://localhost:8001"
    booking_service_url: str = "http://localhost:8002"

    # DeepSeek (trip-service)
    deepseek_api_key: Optional[str] = None
    deepseek_base_url: str = "https://api.deepseek.com/v1"
    deepseek_model: str = "deepseek-reasoner"
    deepseek_max_tokens: int = 30000
    deepseek_temperature: float = 0.7

    # Retell AI (booking-service)
    retell_api_key: Optional[str] = None
    retell_agent_id: Optional[str] = None
    retell_base_url: str = "https://api.retellai.com/v2"
    webhook_secret: Optional[str] = None

    @property
    def async_database_url(self) -> str:
        url = self.database_url
        if url.startswith("postgresql://"):
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        return url

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
