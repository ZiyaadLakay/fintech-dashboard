from pydantic import BaseModel, EmailStr
from datetime import datetime
from uuid import UUID
from typing import Optional


class UserCreate(BaseModel):
    """Schema for creating a new user"""
    oauth_provider: str
    oauth_user_id: str
    name: str
    email: Optional[EmailStr] = None
    profile_picture: Optional[str] = None
    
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


class UserRead(BaseModel):
    """Schema for reading user data"""
    id: UUID
    oauth_provider: str
    oauth_user_id: str
    name: str
    email: Optional[str] = None
    profile_picture: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "oauth_provider": "google",
                "oauth_user_id": "123456789",
                "name": "John Doe",
                "email": "john.doe@example.com",
                "profile_picture": "https://lh3.googleusercontent.com/a/example",
                "created_at": "2024-01-01T00:00:00Z"
            }
        }

