from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/tymepay"
    JWT_SECRET: str = "supersecretkey"
    WEBHOOK_SECRET: str = "mywebhooksecret"
    ENVIRONMENT: str = "local"
    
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

