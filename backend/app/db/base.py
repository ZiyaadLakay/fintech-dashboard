from sqlmodel import SQLModel, create_engine, Session
from typing import Generator
from app.core.config import get_settings

# Get settings
settings = get_settings()

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    echo=True if settings.ENVIRONMENT == "local" else False,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)


def get_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency for getting a database session
    
    Yields:
        SQLModel Session instance
    """
    with Session(engine) as session:
        yield session

