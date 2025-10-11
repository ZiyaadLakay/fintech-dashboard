from sqlmodel import SQLModel
from app.db.base import engine
from app.core.config import get_settings

# Import all models here to ensure they're registered with SQLModel
# Example: from app.models.user import User
# Example: from app.models.transaction import Transaction


def init_db() -> None:
    """
    Initialize the database with tables and seed data if needed
    
    This function should be called on application startup to ensure
    all database tables are created.
    """
    settings = get_settings()
    print(f"Initializing database... (Environment: {settings.ENVIRONMENT})")
    print(f"Connected to database: {settings.DATABASE_URL}")
    
    # Create all tables
    SQLModel.metadata.create_all(engine)
    
    print("Database initialized successfully")


if __name__ == "__main__":
    init_db()

