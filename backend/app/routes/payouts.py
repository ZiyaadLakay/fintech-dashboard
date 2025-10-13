from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List
from uuid import UUID
import httpx

from app.db.base import get_session
from app.models.payout import Payout, PayoutStatus
from app.models.user import User
from app.schemas.payout import PayoutCreate, PayoutRead
from app.core.security import get_current_user
from app.core.config import get_settings
from app.core.tracing import trace_span
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger()


router = APIRouter(
    prefix="/payouts",
    tags=["payouts"]
)


@trace_span("save_payout_to_db")
def save_payout_to_db(payout: Payout, session: Session) -> Payout:
    """
    Save payout to database with tracing.
    
    This function demonstrates tracing on a synchronous DB operation.
    The execution time is logged with correlation ID for observability.
    
    Args:
        payout: Payout instance to save
        session: Database session
        
    Returns:
        Saved payout with generated ID
    """
    session.add(payout)
    session.commit()
    session.refresh(payout)
    return payout


@router.post("", response_model=PayoutRead, status_code=201)
async def create_payout(
    payout_data: PayoutCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new payout request (requires authentication)
    
    Requires a valid JWT token in the Authorization header.
    This endpoint demonstrates function-level tracing on DB operations.
    
    Args:
        payout_data: Payout creation data (amount and currency)
        current_user: Authenticated user (from JWT token)
        session: Database session
        
    Returns:
        Created payout with status "pending"
        
    Example:
        POST /payouts
        Authorization: Bearer <token>
        {
            "amount": "100.00",
            "currency": "USD"
        }
    """
    # Create payout instance for the authenticated user
    payout = Payout(
        user_id=current_user.id,
        amount=payout_data.amount,
        currency=payout_data.currency,
        status=PayoutStatus.PENDING
    )
    
    # Save to database with tracing
    payout = save_payout_to_db(payout, session)
    
    logger.info(
        "payout_created",
        payout_id=str(payout.id),
        user_name=current_user.name,
        amount=str(payout.amount),
        currency=payout.currency
    )
    
    return payout


@router.get("", response_model=List[PayoutRead])
async def list_payouts(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    List payouts for the authenticated user (requires authentication)
    
    Returns paginated payouts for the current user only.
    
    Args:
        page: Page number (starts at 1)
        page_size: Number of items per page (max 100)
        current_user: Authenticated user (from JWT token)
        session: Database session
        
    Returns:
        List of payouts for the authenticated user
        
    Example:
        GET /payouts?page=1&page_size=10
        Authorization: Bearer <token>
    """
    # Calculate offset
    offset = (page - 1) * page_size
    
    # Query payouts for the authenticated user with pagination
    statement = (
        select(Payout)
        .where(Payout.user_id == current_user.id)
        .order_by(Payout.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    
    payouts = session.exec(statement).all()
    
    print(f"Retrieved {len(payouts)} payouts for user {current_user.name} (page {page}, size {page_size})")
    
    return payouts


@router.get("/{payout_id}", response_model=PayoutRead)
async def get_payout(
    payout_id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific payout by ID (requires authentication)
    
    Only returns the payout if it belongs to the authenticated user.
    
    Args:
        payout_id: UUID of the payout
        current_user: Authenticated user (from JWT token)
        session: Database session
        
    Returns:
        Payout details
        
    Raises:
        HTTPException: 404 if payout not found or doesn't belong to user
        
    Example:
        GET /payouts/{payout_id}
        Authorization: Bearer <token>
    """
    payout = session.get(Payout, payout_id)
    
    if not payout:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Verify payout belongs to authenticated user
    if payout.user_id != current_user.id:
        raise HTTPException(
            status_code=404,
            detail="Payout not found"  # Don't reveal that it exists
        )
    
    return payout


@router.post("/{payout_id}/process", status_code=202)
async def process_payout(
    payout_id: UUID,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Process a payout by sending it to the payment provider
    
    This endpoint:
    1. Validates the payout belongs to the user
    2. Sends the payout to the external payment provider
    3. Updates the payout with the provider's transaction ID
    4. Returns acceptance confirmation
    
    The payment provider will asynchronously process the payment and
    send webhooks back to update the status.
    
    In production, replace the mock provider URL with the real provider's API.
    
    Args:
        payout_id: UUID of the payout to process
        current_user: Authenticated user
        session: Database session
        
    Returns:
        Processing confirmation with transaction ID
    """
    # Get the payout
    payout = session.get(Payout, payout_id)
    
    if not payout:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Verify payout belongs to authenticated user
    if payout.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Can only process pending payouts
    if payout.status != PayoutStatus.PENDING:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot process payout with status: {payout.status}"
        )
    
    try:
        # Call the payment provider API
        # In production, set PAYMENT_PROVIDER_URL in environment variables to the real provider's endpoint
        # (e.g., https://api.stripe.com/v1/payouts or https://api.paypal.com/v1/payments/payouts)
        # For mock provider, use localhost to avoid external URL issues
        if settings.PAYMENT_PROVIDER_URL:
            provider_url = settings.PAYMENT_PROVIDER_URL
        else:
            # Use localhost for mock provider (same service)
            # Get actual port (Render uses PORT env var)
            port = settings.get_port()
            provider_url = f"http://127.0.0.1:{port}/mock/payments"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                provider_url,
                json={
                    "payout_id": str(payout_id),
                    "amount": str(payout.amount),
                    "currency": payout.currency
                },
                timeout=10.0
            )
            
            if response.status_code != 200:
                error_detail = response.json().get("detail", "Unknown error")
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Payment provider error: {error_detail}"
                )
            
            provider_response = response.json()
            transaction_id = provider_response.get("transaction_id")
            
            # Update payout with transaction ID from provider
            payout.provider_txn_id = transaction_id
            session.add(payout)
            session.commit()
            
            print(f"Payment sent to provider for payout {payout_id}, transaction: {transaction_id}")
            
            return {
                "success": True,
                "message": "Payment sent to provider for processing",
                "payout_id": str(payout_id),
                "transaction_id": transaction_id,
                "status": "processing"
            }
            
    except httpx.RequestError as e:
        print(f"Error calling payment provider: {e}")
        raise HTTPException(
            status_code=503,
            detail="Payment provider unavailable"
        )

