from sqlmodel import SQLModel, Field
from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4
from enum import Enum
from typing import Optional


class PayoutStatus(str, Enum):
    """Payout status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Payout(SQLModel, table=True):
    """Payout model for storing payout requests"""
    
    __tablename__ = "payouts"
    
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True, description="User who created the payout")
    amount: Decimal = Field(max_digits=10, decimal_places=2, description="Payout amount")
    currency: str = Field(max_length=3, description="Currency code (ISO 4217)")
    status: PayoutStatus = Field(default=PayoutStatus.PENDING, index=True, description="Current payout status")
    provider_txn_id: Optional[str] = Field(default=None, index=True, description="Transaction ID from payment provider")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Payout creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "123e4567-e89b-12d3-a456-426614174000",
                "amount": "100.00",
                "currency": "USD",
                "status": "pending"
            }
        }

