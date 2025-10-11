from functools import lru_cache
from pydantic_settings import BaseSettings
import os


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
    BACKEND_URL: str = "http://localhost:8000"  # External URL for the backend (for webhooks, etc.)
    
    # Payment Provider Configuration
    # In production, set this to the real payment provider URL (e.g., https://api.stripe.com/v1/payouts)
    PAYMENT_PROVIDER_URL: str = ""  # If empty, will use BACKEND_URL/mock/payments

    def get_port(self) -> int:
        """Get the actual port the app is running on (Render uses PORT env var)"""
        return int(os.getenv("PORT", self.BACKEND_PORT))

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

