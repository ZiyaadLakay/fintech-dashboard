from sqlmodel import SQLModel
from app.db.base import engine
from app.core.config import get_settings

# Import all models here to ensure they're registered with SQLModel
from app.models.user import User
from app.models.payout import Payout


def init_db() -> None:
    """
    Initialize the database with tables and minimal seed data
    
    This function should be called on application startup to ensure
    all database tables are created.
    
    For more comprehensive test data, run: python seed.py
    """
    from sqlmodel import Session
    from uuid import UUID
    
    settings = get_settings()
    print(f"Initializing database... (Environment: {settings.ENVIRONMENT})")
    print(f"Connected to database: {settings.DATABASE_URL}")
    
    # Create all tables
    SQLModel.metadata.create_all(engine)
    
    # Create a minimal test user for development (if it doesn't exist)
    # This prevents foreign key errors during initial testing
    test_user_id = UUID("00000000-0000-0000-0000-000000000000")
    with Session(engine) as session:
        existing_user = session.get(User, test_user_id)
        if not existing_user:
            test_user = User(
                id=test_user_id,
                oauth_provider="test",
                oauth_user_id="test_user_001",
                name="Test User",
                email="test@tymepay.com"
            )
            session.add(test_user)
            session.commit()
            print("Created minimal test user for development")
            print("Tip: Run 'python seed.py' for more test data")
    
    print("Database initialized successfully")


if __name__ == "__main__":
    init_db()

