from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Database Configuration
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/tymepay"

    # Security Configuration
    JWT_SECRET: str = "supersecretkey"
    WEBHOOK_SECRET: str = "mywebhooksecret"

    # Environment
    ENVIRONMENT: str = "local"

    # OAuth Settings
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""

    # Frontend URL
    FRONTEND_URL: str = "http://localhost:3000"

    # Backend Server Configuration
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000

    class Config:
        case_sensitive = False
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance
    
    Returns:
        Settings instance loaded from environment variables
    """
    return Settings()

