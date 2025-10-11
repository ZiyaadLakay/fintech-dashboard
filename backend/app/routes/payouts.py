from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List
from uuid import UUID

from app.db.base import get_session
from app.models.payout import Payout, PayoutStatus
from app.models.user import User
from app.schemas.payout import PayoutCreate, PayoutRead
from app.core.security import get_current_user


router = APIRouter(
    prefix="/payouts",
    tags=["payouts"]
)


@router.post("", response_model=PayoutRead, status_code=201)
async def create_payout(
    payout_data: PayoutCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new payout request (requires authentication)
    
    Requires a valid JWT token in the Authorization header.
    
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
    
    # Save to database
    session.add(payout)
    session.commit()
    session.refresh(payout)
    
    print(f"Created payout: {payout.id} for user {current_user.name} - {payout.amount} {payout.currency}")
    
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

