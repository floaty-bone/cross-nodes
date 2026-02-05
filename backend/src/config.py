from pydantic_settings import BaseSettings
from functools import lru_cache
from pydantic import RedisDsn

class Settings(BaseSettings):
    """Application settings and environment variables."""
    
    # Database
    DATABASE_URL: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    
    # Application
    APP_ENV: str = "development"
    DEBUG: bool = True

    # JWT Authentication
    SECRET_KEY: str  # Generate with: openssl rand -hex 32
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # Short-lived access token
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7  # Longer-lived refresh token
    
    # Security
    BCRYPT_ROUNDS: int = 12  # Password hashing cost factor

    # Google OAuth
    GOOGLE_CLIENT_ID: str | None = None
    GOOGLE_CLIENT_SECRET: str | None = None
    GOOGLE_REDIRECT_URI: str | None = None

    # Email Configuration
    SMTP_HOST: str | None = None
    SMTP_PORT: int | None = None
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM: str | None = None
    SMTP_FROM_NAME: str | None = None

    # Frontend URL
    FRONTEND_URL: str | None = None

    # Redis Configuration
    REDIS_URL: RedisDsn = "redis://localhost:6379/0"
    REDIS_QUEUE_NAME: str = "default"
    REDIS_RESULT_TTL: int = 86400  # 24 hours
    REDIS_JOB_TIMEOUT: int = 3600  # 1 hour
    
    # Worker Configuration
    WORKER_CONCURRENCY: int = 4
    WORKER_MAX_JOBS: int = 1000
    WORKER_MAX_IDLE_TIME: int = 600  # 10 minutes

    @property
    def ASYNC_DATABASE_URL(self) -> str:
        """Convert sync DATABASE_URL to async version."""
        # Handle Docker environment
        if "postgres:" in self.DATABASE_URL:
            return self.DATABASE_URL.replace(
                "postgresql://",
                "postgresql+asyncpg://"
            )
        else:
            return self.DATABASE_URL.replace(
                "postgresql://",
                "postgresql+asyncpg://"
            )
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Cached settings instance.
    Using lru_cache ensures settings are loaded only once.
    """
    return Settings()


settings = get_settings()