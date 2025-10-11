from pydantic import BaseModel, Field, condecimal
from datetime import datetime
from decimal import Decimal
from uuid import UUID
from typing import Optional
from app.models.payout import PayoutStatus


class PayoutCreate(BaseModel):
    """Schema for creating a new payout"""
    amount: condecimal(max_digits=10, decimal_places=2, gt=0) = Field(
        description="Payout amount (must be positive)"
    )
    currency: str = Field(
        min_length=3,
        max_length=3,
        pattern="^[A-Z]{3}$",
        description="Currency code (ISO 4217, e.g., USD, EUR, GBP)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "amount": "100.00",
                "currency": "USD"
            }
        }


class PayoutRead(BaseModel):
    """Schema for reading payout data"""
    id: UUID
    user_id: UUID
    amount: Decimal
    currency: str
    status: PayoutStatus
    provider_txn_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": "987fcdeb-51a2-43c1-9012-345678901234",
                "amount": "100.00",
                "currency": "USD",
                "status": "pending",
                "provider_txn_id": None,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }


class PayoutUpdate(BaseModel):
    """Schema for updating payout status"""
    status: PayoutStatus
    provider_txn_id: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "provider_txn_id": "txn_1234567890"
            }
        }

