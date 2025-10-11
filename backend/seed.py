#!/usr/bin/env python3
"""
Database seeding script for TymePay

Creates test users and sample payouts for development and testing.

Usage:
    python seed.py              # Seed database
    python seed.py --clear      # Clear all data first, then seed
    python seed.py --users-only # Only create users
"""

import argparse
from decimal import Decimal
from uuid import UUID
from datetime import datetime, timedelta
from sqlmodel import Session, select

from app.db.base import engine
from app.models.user import User
from app.models.payout import Payout, PayoutStatus
from app.core.config import get_settings


# Test user data
TEST_USERS = [
    {
        "id": UUID("00000000-0000-0000-0000-000000000000"),
        "oauth_provider": "test",
        "oauth_user_id": "test_user_001",
        "name": "Test User",
        "email": "test@tymepay.com"
    },
    {
        "id": UUID("11111111-1111-1111-1111-111111111111"),
        "oauth_provider": "google",
        "oauth_user_id": "google_123456",
        "name": "Alice Johnson",
        "email": "alice.johnson@example.com"
    },
    {
        "id": UUID("22222222-2222-2222-2222-222222222222"),
        "oauth_provider": "github",
        "oauth_user_id": "github_789012",
        "name": "Bob Smith",
        "email": "bob.smith@example.com"
    },
    {
        "id": UUID("33333333-3333-3333-3333-333333333333"),
        "oauth_provider": "google",
        "oauth_user_id": "google_345678",
        "name": "Carol White",
        "email": "carol.white@example.com"
    }
]


# Sample payout data
SAMPLE_PAYOUTS = [
    # Pending payouts
    {"amount": "100.00", "currency": "USD", "status": PayoutStatus.PENDING, "days_ago": 0},
    {"amount": "250.50", "currency": "EUR", "status": PayoutStatus.PENDING, "days_ago": 0},
    {"amount": "75.25", "currency": "GBP", "status": PayoutStatus.PENDING, "days_ago": 1},
    
    # Processing payouts
    {"amount": "500.00", "currency": "USD", "status": PayoutStatus.PROCESSING, "days_ago": 0, "txn_id": "txn_proc_001"},
    {"amount": "150.75", "currency": "EUR", "status": PayoutStatus.PROCESSING, "days_ago": 1, "txn_id": "txn_proc_002"},
    
    # Completed payouts
    {"amount": "1000.00", "currency": "USD", "status": PayoutStatus.COMPLETED, "days_ago": 2, "txn_id": "txn_comp_001"},
    {"amount": "200.00", "currency": "EUR", "status": PayoutStatus.COMPLETED, "days_ago": 3, "txn_id": "txn_comp_002"},
    {"amount": "350.50", "currency": "GBP", "status": PayoutStatus.COMPLETED, "days_ago": 5, "txn_id": "txn_comp_003"},
    {"amount": "50.00", "currency": "USD", "status": PayoutStatus.COMPLETED, "days_ago": 7, "txn_id": "txn_comp_004"},
    {"amount": "175.25", "currency": "EUR", "status": PayoutStatus.COMPLETED, "days_ago": 10, "txn_id": "txn_comp_005"},
    
    # Failed payouts
    {"amount": "99.99", "currency": "USD", "status": PayoutStatus.FAILED, "days_ago": 1, "txn_id": "txn_fail_001"},
    {"amount": "125.00", "currency": "EUR", "status": PayoutStatus.FAILED, "days_ago": 4, "txn_id": "txn_fail_002"},
]


def clear_database(session: Session):
    """Clear all data from the database"""
    print("🗑️  Clearing database...")
    
    # Delete in correct order (payouts first due to foreign key)
    payouts_deleted = session.query(Payout).delete()
    users_deleted = session.query(User).delete()
    session.commit()
    
    print(f"   Deleted {payouts_deleted} payouts")
    print(f"   Deleted {users_deleted} users")


def seed_users(session: Session):
    """Create test users"""
    print("\n👥 Seeding users...")
    
    created_count = 0
    updated_count = 0
    
    for user_data in TEST_USERS:
        existing_user = session.get(User, user_data["id"])
        
        if existing_user:
            # Update existing user
            for key, value in user_data.items():
                setattr(existing_user, key, value)
            updated_count += 1
        else:
            # Create new user
            user = User(**user_data)
            session.add(user)
            created_count += 1
    
    session.commit()
    
    print(f"   ✅ Created {created_count} users")
    print(f"   🔄 Updated {updated_count} existing users")
    
    return TEST_USERS


def seed_payouts(session: Session, users: list):
    """Create sample payouts"""
    print("\n💰 Seeding payouts...")
    
    created_count = 0
    
    # Distribute payouts across users
    user_index = 0
    
    for payout_data in SAMPLE_PAYOUTS:
        # Rotate through users
        user = users[user_index % len(users)]
        user_index += 1
        
        # Calculate timestamps
        days_ago = payout_data.get("days_ago", 0)
        created_at = datetime.utcnow() - timedelta(days=days_ago)
        updated_at = created_at
        
        # Add some time difference for processing/completed statuses
        if payout_data["status"] in [PayoutStatus.PROCESSING, PayoutStatus.COMPLETED, PayoutStatus.FAILED]:
            updated_at = created_at + timedelta(hours=2)
        
        payout = Payout(
            user_id=user["id"],
            amount=Decimal(payout_data["amount"]),
            currency=payout_data["currency"],
            status=payout_data["status"],
            provider_txn_id=payout_data.get("txn_id"),
            created_at=created_at,
            updated_at=updated_at
        )
        
        session.add(payout)
        created_count += 1
    
    session.commit()
    
    print(f"   ✅ Created {created_count} payouts")
    
    # Print summary by status
    for status in PayoutStatus:
        count = len([p for p in SAMPLE_PAYOUTS if p["status"] == status])
        if count > 0:
            print(f"      - {status.value}: {count}")


def print_summary(session: Session):
    """Print database summary"""
    print("\n" + "=" * 60)
    print("📊 DATABASE SUMMARY")
    print("=" * 60)
    
    user_count = session.query(User).count()
    payout_count = session.query(Payout).count()
    
    print(f"👥 Users: {user_count}")
    print(f"💰 Payouts: {payout_count}")
    
    # Payouts by status
    print("\nPayouts by Status:")
    for status in PayoutStatus:
        count = session.query(Payout).filter(Payout.status == status).count()
        if count > 0:
            print(f"  {status.value.capitalize()}: {count}")
    
    # Payouts by currency
    print("\nPayouts by Currency:")
    currencies = session.query(Payout.currency).distinct().all()
    for (currency,) in currencies:
        count = session.query(Payout).filter(Payout.currency == currency).count()
        total = session.query(Payout).filter(Payout.currency == currency).with_entities(Payout.amount).all()
        total_amount = sum(t[0] for t in total)
        print(f"  {currency}: {count} payouts, Total: {total_amount:.2f} {currency}")
    
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(description="Seed the TymePay database")
    parser.add_argument("--clear", action="store_true", help="Clear all data before seeding")
    parser.add_argument("--users-only", action="store_true", help="Only seed users, not payouts")
    args = parser.parse_args()
    
    settings = get_settings()
    
    print("🌱 TymePay Database Seeding")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"Database: {settings.DATABASE_URL.split('@')[-1]}")  # Hide credentials
    print("")
    
    with Session(engine) as session:
        # Clear database if requested
        if args.clear:
            clear_database(session)
        
        # Seed users
        users = seed_users(session)
        
        # Seed payouts unless users-only flag is set
        if not args.users_only:
            seed_payouts(session, users)
        
        # Print summary
        print_summary(session)
    
    print("\n✅ Database seeding completed successfully!")


if __name__ == "__main__":
    main()

