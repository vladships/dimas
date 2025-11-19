"""
Central configuration management using Pydantic.
Loads from environment variables and .env file.
"""
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, PostgresDsn, RedisDsn


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    app_name: str = Field(default="ETL Platform", description="Application name")
    app_version: str = Field(default="1.0.0", description="Application version")
    environment: str = Field(default="development", description="Environment (development, production)")
    debug: bool = Field(default=False, description="Debug mode")

    # API Server
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    api_workers: int = Field(default=4, description="Number of API workers")

    # PostgreSQL Database
    postgres_host: str = Field(default="localhost", description="PostgreSQL host")
    postgres_port: int = Field(default=5432, description="PostgreSQL port")
    postgres_user: str = Field(default="etl_user", description="PostgreSQL user")
    postgres_password: str = Field(default="etl_password", description="PostgreSQL password")
    postgres_db: str = Field(default="etl_platform", description="PostgreSQL database name")

    # Redis
    redis_host: str = Field(default="localhost", description="Redis host")
    redis_port: int = Field(default=6379, description="Redis port")
    redis_db: int = Field(default=0, description="Redis database number")
    redis_password: Optional[str] = Field(default=None, description="Redis password")

    # NetSuite Configuration (placeholders)
    netsuite_account_id: str = Field(default="TSTDRV123456", description="NetSuite account ID")
    netsuite_consumer_key: str = Field(default="your_consumer_key", description="NetSuite consumer key")
    netsuite_consumer_secret: str = Field(default="your_consumer_secret", description="NetSuite consumer secret")
    netsuite_token_key: str = Field(default="your_token_key", description="NetSuite token key")
    netsuite_token_secret: str = Field(default="your_token_secret", description="NetSuite token secret")
    netsuite_base_url: str = Field(default="https://TSTDRV123456.suitetalk.api.netsuite.com", description="NetSuite base URL")

    # GitHub Configuration (placeholder)
    github_token: str = Field(default="ghp_your_token_here", description="GitHub personal access token")
    github_org: Optional[str] = Field(default=None, description="GitHub organization (optional)")
    github_user: Optional[str] = Field(default="octocat", description="GitHub user")

    # ETL Configuration
    default_batch_size: int = Field(default=1000, description="Default batch size for data loading")
    max_retries: int = Field(default=3, description="Maximum number of retries for failed requests")
    retry_backoff_factor: float = Field(default=2.0, description="Backoff factor for retries")
    request_timeout: int = Field(default=30, description="Request timeout in seconds")
    rate_limit_delay: float = Field(default=1.0, description="Delay between rate-limited requests")

    # Celery Configuration
    celery_broker_url: Optional[str] = Field(default=None, description="Celery broker URL")
    celery_result_backend: Optional[str] = Field(default=None, description="Celery result backend")
    celery_task_track_started: bool = Field(default=True, description="Track task started state")
    celery_task_time_limit: int = Field(default=3600, description="Task time limit in seconds")

    # Logging
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format (json or text)")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="allow"
    )

    @property
    def database_url(self) -> str:
        """Construct PostgreSQL database URL."""
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def async_database_url(self) -> str:
        """Construct async PostgreSQL database URL."""
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        """Construct Redis URL."""
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def broker_url(self) -> str:
        """Get Celery broker URL (defaults to Redis URL)."""
        return self.celery_broker_url or self.redis_url

    @property
    def result_backend(self) -> str:
        """Get Celery result backend URL (defaults to Redis URL)."""
        return self.celery_result_backend or self.redis_url


# Global settings instance
settings = Settings()
