from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from typing import List
from uuid import UUID

from app.db.base import get_session
from app.models.payout import Payout, PayoutStatus
from app.schemas.payout import PayoutCreate, PayoutRead


router = APIRouter(
    prefix="/payouts",
    tags=["payouts"]
)


@router.post("", response_model=PayoutRead, status_code=201)
async def create_payout(
    payout_data: PayoutCreate,
    session: Session = Depends(get_session)
):
    """
    Create a new payout request
    
    Args:
        payout_data: Payout creation data (amount and currency)
        session: Database session
        
    Returns:
        Created payout with status "pending"
    """
    # TODO: Get user_id from authentication context
    # For now, using a dummy UUID - this should come from the authenticated user
    dummy_user_id = UUID("00000000-0000-0000-0000-000000000000")
    
    # Create payout instance
    payout = Payout(
        user_id=dummy_user_id,
        amount=payout_data.amount,
        currency=payout_data.currency,
        status=PayoutStatus.PENDING
    )
    
    # Save to database
    session.add(payout)
    session.commit()
    session.refresh(payout)
    
    print(f"Created payout: {payout.id} for amount {payout.amount} {payout.currency}")
    
    return payout


@router.get("", response_model=List[PayoutRead])
async def list_payouts(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    session: Session = Depends(get_session)
):
    """
    List payouts with pagination
    
    Args:
        page: Page number (starts at 1)
        page_size: Number of items per page (max 100)
        session: Database session
        
    Returns:
        List of payouts for the current page
    """
    # TODO: Filter by authenticated user
    # For now, returning all payouts
    
    # Calculate offset
    offset = (page - 1) * page_size
    
    # Query payouts with pagination
    statement = (
        select(Payout)
        .order_by(Payout.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    
    payouts = session.exec(statement).all()
    
    print(f"Retrieved {len(payouts)} payouts (page {page}, size {page_size})")
    
    return payouts


@router.get("/{payout_id}", response_model=PayoutRead)
async def get_payout(
    payout_id: UUID,
    session: Session = Depends(get_session)
):
    """
    Get a specific payout by ID
    
    Args:
        payout_id: UUID of the payout
        session: Database session
        
    Returns:
        Payout details
        
    Raises:
        HTTPException: 404 if payout not found
    """
    payout = session.get(Payout, payout_id)
    
    if not payout:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # TODO: Verify payout belongs to authenticated user
    
    return payout

