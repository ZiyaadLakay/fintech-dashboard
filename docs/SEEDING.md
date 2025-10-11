# Database Seeding Guide

This guide explains how to seed the TymePay database with test data for development and testing.

## Overview

The seed script (`seed.py`) populates your database with realistic test data:
- Multiple users with different OAuth providers
- Sample payouts in various states
- Multiple currencies
- Realistic timestamps spread over time

## Quick Start

### Using the Script (Recommended)

```bash
# From project root
./scripts/seed-db.sh

# Clear existing data and reseed
./scripts/seed-db.sh --clear

# Only create users (no payouts)
./scripts/seed-db.sh --users-only
```

The script automatically:
- Detects if backend is running in Docker or locally
- Installs dependencies if needed
- Runs the seed command

### Using Python Directly

```bash
# From backend directory
cd backend

# Activate virtual environment (if using local Python)
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Seed database
python seed.py

# With options
python seed.py --clear           # Clear existing data first
python seed.py --users-only      # Only create users
python seed.py --payouts-only    # Only create payouts (requires users)
```

## What Gets Created

### Users (4 total)

1. **Test User (Google)**
   - Name: Test User
   - Email: test@example.com
   - Provider: Google
   - ID: 00000000-0000-0000-0000-000000000000

2. **Alice Johnson (Google)**
   - Name: Alice Johnson
   - Email: alice@gmail.com
   - Provider: Google

3. **Bob Smith (GitHub)**
   - Name: Bob Smith
   - Email: bob@github.com
   - Provider: GitHub

4. **Carol White (GitHub)**
   - Name: Carol White
   - Email: carol@github.com
   - Provider: GitHub

### Payouts (12+ total)

Sample payouts distributed across:
- **Statuses**: pending, processing, completed, failed
- **Currencies**: USD, EUR, GBP, ZAR
- **Amounts**: Various amounts from $10 to $1000
- **Dates**: Spread over the last 10 days

**Example Payouts:**

| User | Amount | Currency | Status | Days Ago |
|------|--------|----------|--------|----------|
| Test User | $100.00 | USD | pending | 0 |
| Test User | €250.00 | EUR | processing | 1 |
| Alice | $500.00 | USD | completed | 2 |
| Test User | £75.50 | GBP | failed | 3 |
| Bob | $1000.00 | USD | completed | 5 |
| Carol | R850.00 | ZAR | completed | 7 |

## Command Options

### `--clear`

Clears all existing data before seeding.

```bash
python seed.py --clear
```

**Warning**: This deletes all payouts and users from the database!

**Use cases:**
- Reset database to known state
- Clean up after testing
- Start fresh with test data

### `--users-only`

Creates only users, no payouts.

```bash
python seed.py --users-only
```

**Use cases:**
- Test user authentication
- Set up users before manual payout testing
- Isolate user-related functionality

### `--payouts-only`

Creates only payouts (requires users to exist).

```bash
python seed.py --payouts-only
```

**Use cases:**
- Add more payouts to existing users
- Test payout-specific features
- Refresh payout data without changing users

## Database Requirements

### Prerequisites

1. **Backend must be running**
   ```bash
   # Using Docker
   ./scripts/start-dev.sh
   
   # Or locally
   cd backend
   uvicorn app.main:app --reload
   ```

2. **Database must be accessible**
   - Docker: PostgreSQL container running
   - Local: PostgreSQL server running and configured in `.env`

### Connection String

The seed script uses the `DATABASE_URL` from your environment:

```bash
# .env file
DATABASE_URL=postgresql://postgres:password@localhost:5432/tymepay
```

For Docker, use the internal network:
```bash
DATABASE_URL=postgresql://postgres:password@db:5432/tymepay
```

## Verification

### Check Users

```bash
# Using psql
psql postgresql://postgres:password@localhost:5432/tymepay \
  -c "SELECT name, email, oauth_provider FROM \"user\";"

# Using Docker
docker exec -it tymepay-db psql -U postgres -d tymepay \
  -c "SELECT name, email, oauth_provider FROM \"user\";"
```

Expected output:
```
      name       |      email       | oauth_provider 
-----------------+------------------+----------------
 Test User       | test@example.com | google
 Alice Johnson   | alice@gmail.com  | google
 Bob Smith       | bob@github.com   | github
 Carol White     | carol@github.com | github
```

### Check Payouts

```bash
psql postgresql://postgres:password@localhost:5432/tymepay \
  -c "SELECT amount, currency, status FROM payout ORDER BY created_at DESC LIMIT 5;"
```

Expected output:
```
  amount  | currency |   status   
----------+----------+------------
  100.00  | USD      | pending
  250.00  | EUR      | processing
  500.00  | USD      | completed
   75.50  | GBP      | failed
 1000.00  | USD      | completed
```

## Customizing Seed Data

### Edit the Seed Script

Open `backend/seed.py` and modify the data:

```python
# Add more users
users = [
    {
        "oauth_provider": "google",
        "oauth_user_id": "google_999",
        "name": "Your Name",
        "email": "your@email.com",
    },
    # ... more users
]

# Add more payouts
sample_payouts = [
    {
        "amount": "250.00",
        "currency": "USD",
        "status": PayoutStatus.PENDING,
        "days_ago": 0
    },
    # ... more payouts
]
```

### Create Custom Seed Script

```python
# custom_seed.py
from sqlmodel import Session
from app.db.base import engine
from app.models.user import User
from app.models.payout import Payout, PayoutStatus

with Session(engine) as session:
    # Create user
    user = User(
        oauth_provider="google",
        oauth_user_id="custom_123",
        name="Custom User",
        email="custom@example.com"
    )
    session.add(user)
    session.commit()
    
    # Create payouts
    payout = Payout(
        user_id=user.id,
        amount="100.00",
        currency="USD",
        status=PayoutStatus.PENDING
    )
    session.add(payout)
    session.commit()
    
    print("Custom seed complete!")
```

Run it:
```bash
python custom_seed.py
```

## Troubleshooting

### "Connection refused" Error

**Problem**: Can't connect to database

**Solutions**:
1. Make sure backend is running:
   ```bash
   docker ps  # Check if tymepay-db is running
   ```

2. Check DATABASE_URL in `.env`:
   ```bash
   echo $DATABASE_URL
   ```

3. Wait a few seconds for database to fully start

### "Duplicate key" Error

**Problem**: Data already exists

**Solution**: Use `--clear` flag:
```bash
python seed.py --clear
```

Or manually delete existing data:
```bash
psql postgresql://postgres:password@localhost:5432/tymepay \
  -c "DELETE FROM payout; DELETE FROM \"user\";"
```

### "Module not found" Error

**Problem**: Dependencies not installed

**Solution**: Install requirements:
```bash
cd backend
pip install -r requirements.txt
```

### Script Doesn't Work in Docker

**Problem**: Running seed script from host, but backend is in Docker

**Solution**: Use Docker exec:
```bash
docker exec -it tymepay-backend python seed.py
```

Or use the helper script:
```bash
./scripts/seed-db.sh
```

## Testing with Seeded Data

### 1. Test Authentication

Get a token for the test user:
```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "00000000-0000-0000-0000-000000000000"}'
```

### 2. Test Payout Listing

```bash
# Get payouts for test user (need token from step 1)
curl -X GET http://localhost:8000/payouts \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### 3. Test Payout Creation

```bash
curl -X POST http://localhost:8000/payouts \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -H "Content-Type: application/json" \
  -d '{"amount": "150.00", "currency": "USD"}'
```

## Best Practices

1. **Seed after migrations**: Always seed after database schema changes

2. **Use --clear for tests**: Start tests with a clean slate
   ```bash
   python seed.py --clear
   pytest
   ```

3. **Keep seed data realistic**: Use realistic amounts, dates, and statuses

4. **Version control**: Don't commit custom local seed data

5. **Document custom data**: If you add custom seed data, document it

## Production Warning

⚠️ **NEVER run seed scripts in production!**

The seed script:
- Uses hardcoded passwords and secrets
- Creates test accounts
- May delete existing data with `--clear`

For production:
- Use proper database migrations (Alembic)
- Use secure user registration
- Never delete production data

## Related Documentation

- [Models Documentation](./MODELS.md) - Database schema details
- [API Documentation](./API.md) - API endpoints for testing
- [Backend README](./BACKEND.md) - Backend setup and configuration

