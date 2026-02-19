"""Application configuration — environment-driven settings.

Uses pydantic-settings for type-safe configuration management.
All secrets and environment-specific values come from env vars or .env files.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        app_name: Display name of the application.
        app_version: Semantic version string.
        environment: Runtime environment (development, staging, production).
        debug: Whether debug mode is enabled.
        database_url: Path to the SQLite database file.
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        cors_origins: Comma-separated list of allowed CORS origins.
    """

    app_name: str = "Hotel Order System"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = False
    database_url: str = "./database/hotel_orders.db"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:3000"

    @property
    def is_production(self) -> bool:
        """Whether the application is running in production."""
        return self.environment == "production"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get cached application settings.

    Uses lru_cache to ensure settings are loaded once and reused.

    Returns:
        The application Settings instance.
    """
    return Settings()