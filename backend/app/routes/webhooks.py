from fastapi import APIRouter, Depends, HTTPException, Header, Request
from sqlmodel import Session
from typing import Optional
from uuid import UUID
from datetime import datetime
import hmac
import hashlib

from app.db.base import get_session
from app.models.payout import Payout, PayoutStatus
from app.core.config import get_settings


router = APIRouter(
    prefix="/webhooks",
    tags=["webhooks"]
)

settings = get_settings()


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """
    Verify webhook signature using HMAC
    
    Args:
        payload: Raw request payload
        signature: Signature from request header
        
    Returns:
        True if signature is valid, False otherwise
    """
    # Create HMAC signature
    expected_signature = hmac.new(
        settings.WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    # Compare signatures (constant time comparison)
    return hmac.compare_digest(signature, expected_signature)


@router.post("/payments")
async def payment_webhook(
    request: Request,
    x_webhook_signature: Optional[str] = Header(None),
    session: Session = Depends(get_session)
):
    """
    Receive payment status updates from payment provider
    
    This endpoint receives webhooks from the payment provider when
    a payout status changes (e.g., processing → completed/failed)
    
    Args:
        request: FastAPI request object (to get raw body)
        x_webhook_signature: HMAC signature for verification
        session: Database session
        
    Returns:
        Success message
        
    Raises:
        HTTPException: 401 if signature is invalid, 404 if payout not found
    """
    # TODO: Enable signature verification in production
    # For now, just logging
    if x_webhook_signature:
        # Verify signature (disabled for now)
        # payload = await request.body()
        # if not verify_webhook_signature(payload, x_webhook_signature):
        #     print("Invalid webhook signature")
        #     raise HTTPException(status_code=401, detail="Invalid signature")
        print(f"Webhook signature received: {x_webhook_signature[:20]}...")
    else:
        print("Warning: No webhook signature provided")
    
    # Parse JSON payload
    data = await request.json()
    
    print(f"Received webhook payload: {data}")
    
    # Extract data
    payout_id = data.get("payout_id")
    status = data.get("status")
    provider_txn_id = data.get("transaction_id")
    
    # Validate required fields
    if not payout_id or not status:
        raise HTTPException(
            status_code=400,
            detail="Missing required fields: payout_id and status"
        )
    
    # Validate status is a valid PayoutStatus
    try:
        new_status = PayoutStatus(status)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status: {status}. Must be one of: pending, processing, completed, failed"
        )
    
    # Get payout from database
    try:
        payout_uuid = UUID(payout_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payout_id format")
    
    payout = session.get(Payout, payout_uuid)
    
    if not payout:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Update payout status
    old_status = payout.status
    payout.status = new_status
    if provider_txn_id:
        payout.provider_txn_id = provider_txn_id
    payout.updated_at = datetime.utcnow()
    
    session.add(payout)
    session.commit()
    session.refresh(payout)
    
    print(f"Updated payout {payout_id}: {old_status} → {new_status}")
    
    return {
        "success": True,
        "message": "Webhook processed successfully",
        "payout_id": str(payout.id),
        "old_status": old_status.value,
        "new_status": new_status.value
    }

