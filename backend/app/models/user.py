from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional


class User(SQLModel, table=True):
    """User model for storing OAuth authenticated users"""
    
    __tablename__ = "users"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    oauth_provider: str = Field(index=True, description="OAuth provider (e.g., 'google', 'github')")
    oauth_user_id: str = Field(index=True, description="User ID from OAuth provider")
    name: str = Field(description="User's display name")
    email: Optional[str] = Field(default=None, index=True, description="User's email address")
    profile_picture: Optional[str] = Field(default=None, description="User's profile picture URL from OAuth provider")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Account creation timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "oauth_provider": "google",
                "oauth_user_id": "123456789",
                "name": "John Doe",
                "email": "john.doe@example.com",
                "profile_picture": "https://lh3.googleusercontent.com/a/example"
            }
        }

