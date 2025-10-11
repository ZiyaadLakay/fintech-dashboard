from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, condecimal
from typing import Optional
from uuid import uuid4
import random


router = APIRouter(
    prefix="/mock",
    tags=["mock-provider"]
)


class PaymentRequest(BaseModel):
    """Request to simulate payment processing"""
    payout_id: str = Field(description="Payout ID to process")
    amount: condecimal(max_digits=10, decimal_places=2, gt=0) = Field(
        description="Payment amount"
    )
    currency: str = Field(
        min_length=3,
        max_length=3,
        description="Currency code (ISO 4217)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "payout_id": "123e4567-e89b-12d3-a456-426614174000",
                "amount": "100.00",
                "currency": "USD"
            }
        }


class PaymentResponse(BaseModel):
    """Response from simulated payment provider"""
    success: bool = Field(description="Whether the request was accepted")
    transaction_id: str = Field(description="Provider's transaction ID")
    status: str = Field(description="Initial payment status")
    message: Optional[str] = Field(default=None, description="Additional message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "transaction_id": "txn_abc123def456",
                "status": "processing",
                "message": "Payment is being processed"
            }
        }


@router.post("/payments", response_model=PaymentResponse)
async def process_payment(payment: PaymentRequest):
    """
    Simulate external payment provider API
    
    This endpoint simulates a third-party payment provider that:
    1. Accepts payment requests
    2. Returns a transaction ID
    3. Processes payments asynchronously
    4. Sends webhooks with status updates
    
    In a real system, this would be replaced with actual provider integration.
    
    Args:
        payment: Payment request data
        
    Returns:
        Simulated payment response with transaction ID
        
    Raises:
        HTTPException: 400 for invalid requests (simulated validation errors)
    """
    print(f"Mock Provider: Processing payment for payout {payment.payout_id}")
    print(f"  Amount: {payment.amount} {payment.currency}")
    
    # Simulate validation errors (10% chance)
    if random.random() < 0.1:
        error_messages = [
            "Insufficient funds in provider account",
            "Invalid beneficiary account",
            "Currency not supported",
            "Amount exceeds daily limit"
        ]
        error_msg = random.choice(error_messages)
        print(f"Mock Provider: Simulating error - {error_msg}")
        raise HTTPException(status_code=400, detail=error_msg)
    
    # Generate fake transaction ID
    transaction_id = f"txn_{uuid4().hex[:16]}"
    
    # Simulate different initial statuses
    # 90% processing, 10% immediate completion
    if random.random() < 0.9:
        status = "processing"
        message = "Payment is being processed"
    else:
        status = "completed"
        message = "Payment completed immediately"
    
    print(f"Mock Provider: Created transaction {transaction_id} with status '{status}'")
    
    # TODO: In a real system, trigger async webhook after delay
    # For now, webhooks would need to be triggered manually or via background task
    
    return PaymentResponse(
        success=True,
        transaction_id=transaction_id,
        status=status,
        message=message
    )


@router.get("/health")
async def mock_provider_health():
    """
    Health check endpoint for mock provider
    
    Returns:
        Provider status
    """
    return {
        "status": "healthy",
        "provider": "Mock Payment Provider",
        "version": "1.0.0",
        "message": "This is a simulated payment provider for testing"
    }

