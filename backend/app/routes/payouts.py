from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlmodel import Session, select
from typing import List
from uuid import UUID
import httpx
import asyncio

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


async def simulate_webhook_callback(payout_id: str, transaction_id: str):
    """
    Simulate webhook callback from payment provider after processing delay
    """
    import random
    
    # Simulate initial processing delay (2-4 seconds randomly)
    initial_delay = random.uniform(2.0, 8.0)
    await asyncio.sleep(initial_delay)
    
    try:
        # Call webhook to update status to processing
        async with httpx.AsyncClient() as client:
            await client.post(
                "http://localhost:8000/webhooks/payments",
                json={
                    "payout_id": payout_id,
                    "status": "processing",
                    "transaction_id": transaction_id
                },
                timeout=10.0
            )
        
        # Simulate more processing delay (2-5 seconds randomly)
        processing_delay = random.uniform(2.0, 5.0)
        await asyncio.sleep(processing_delay)
        
        # Call webhook to update status to completed (90% success rate)
        final_status = "completed" if random.random() < 0.9 else "failed"
        
        async with httpx.AsyncClient() as client:
            await client.post(
                "http://localhost:8000/webhooks/payments",
                json={
                    "payout_id": payout_id,
                    "status": final_status,
                    "transaction_id": transaction_id
                },
                timeout=10.0
            )
            
        print(f"Webhook simulation completed for payout {payout_id} with status: {final_status}")
    except Exception as e:
        print(f"Error in webhook simulation: {e}")


@router.post("/{payout_id}/simulate", status_code=202)
async def simulate_payout_processing(
    payout_id: UUID,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Simulate the complete payment processing flow for a payout
    
    This endpoint simulates:
    1. Sending payout to mock payment provider
    2. Provider returns transaction ID
    3. Provider processes payment (async)
    4. Provider sends webhook callbacks with status updates
    
    Args:
        payout_id: UUID of the payout to process
        background_tasks: FastAPI background tasks
        current_user: Authenticated user
        session: Database session
        
    Returns:
        Acceptance message with transaction ID
    """
    # Get the payout
    payout = session.get(Payout, payout_id)
    
    if not payout:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Verify payout belongs to authenticated user
    if payout.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Payout not found")
    
    # Can only simulate pending payouts
    if payout.status != PayoutStatus.PENDING:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot simulate payout with status: {payout.status}"
        )
    
    try:
        # Step 1: Call mock payment provider
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8000/mock/payments",
                json={
                    "payout_id": str(payout_id),
                    "amount": str(payout.amount),
                    "currency": payout.currency
                },
                timeout=10.0
            )
            
            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail="Payment provider rejected the request"
                )
            
            provider_response = response.json()
            transaction_id = provider_response.get("transaction_id")
            
            # Update payout with transaction ID
            payout.provider_txn_id = transaction_id
            session.add(payout)
            session.commit()
            
            print(f"Payment initiated for payout {payout_id}, transaction: {transaction_id}")
            
            # Step 2: Schedule webhook callbacks in background
            background_tasks.add_task(simulate_webhook_callback, str(payout_id), transaction_id)
            
            return {
                "success": True,
                "message": "Payment processing initiated",
                "payout_id": str(payout_id),
                "transaction_id": transaction_id,
                "status": "accepted"
            }
            
    except httpx.RequestError as e:
        print(f"Error calling payment provider: {e}")
        raise HTTPException(
            status_code=503,
            detail="Payment provider unavailable"
        )

