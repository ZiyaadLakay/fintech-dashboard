# Database Seeding Guide

Complete guide for populating the TymePay database with test data.

## Quick Start

```bash
# 1. Make sure backend is running
./scripts/start-dev.sh

# 2. Seed the database
./scripts/seed-db.sh
```

That's it! Your database now has test users and payouts.

## Seed Script

The `seed.py` script creates realistic test data for development and testing.

### Basic Usage

```bash
# Seed database with test data
python seed.py

# Clear all data and reseed (fresh start)
python seed.py --clear

# Only create users (no payouts)
python seed.py --users-only
```

### Using the Shell Script

For convenience, use the wrapper script that works with both Docker and local setups:

```bash
# Basic seeding
./scripts/seed-db.sh

# Clear and reseed
./scripts/seed-db.sh --clear

# Users only
./scripts/seed-db.sh --users-only
```

## Test Data Created

### Users (4 total)

| ID | Name | OAuth Provider | Email |
|----|------|----------------|-------|
| `00000000-...` | Test User | test | test@tymepay.com |
| `11111111-...` | Alice Johnson | google | alice.johnson@example.com |
| `22222222-...` | Bob Smith | github | bob.smith@example.com |
| `33333333-...` | Carol White | google | carol.white@example.com |

### Payouts (12+ total)

Distributed across users with realistic data:

**By Status:**
- Pending: 3 payouts (recent)
- Processing: 2 payouts (with transaction IDs)
- Completed: 5 payouts (spanning 10 days)
- Failed: 2 payouts (with transaction IDs)

**By Currency:**
- USD: ~40%
- EUR: ~40%
- GBP: ~20%

**Date Distribution:**
- Today: 4 payouts
- 1-3 days ago: 4 payouts
- 4-7 days ago: 2 payouts
- 8-10 days ago: 2 payouts

## Examples

### Reset and Start Fresh

```bash
# Stop services
./scripts/stop-dev.sh

# Start services (creates clean database)
./scripts/start-dev.sh

# Seed with test data
./scripts/seed-db.sh
```

### Add More Data Without Clearing

```bash
# Run seed script multiple times to add more data
./scripts/seed-db.sh
./scripts/seed-db.sh
./scripts/seed-db.sh

# Note: Users won't be duplicated (updated instead)
# Payouts will be added each time
```

### Development Workflow

```bash
# Start services
./scripts/start-dev.sh

# Initial seed
./scripts/seed-db.sh

# Make code changes, test...

# Reset data if needed
./scripts/seed-db.sh --clear

# Test the API
./scripts/test-api.sh
```

## Seed Script Output

When you run the seed script, you'll see:

```
🌱 TymePay Database Seeding
Environment: local
Database: localhost:5432/tymepay

👥 Seeding users...
   ✅ Created 4 users
   🔄 Updated 0 existing users

💰 Seeding payouts...
   ✅ Created 12 payouts
      - pending: 3
      - processing: 2
      - completed: 5
      - failed: 2

============================================================
📊 DATABASE SUMMARY
============================================================
👥 Users: 4
💰 Payouts: 12

Payouts by Status:
  Pending: 3
  Processing: 2
  Completed: 5
  Failed: 2

Payouts by Currency:
  USD: 5 payouts, Total: 2075.24 USD
  EUR: 5 payouts, Total: 951.50 EUR
  GBP: 2 payouts, Total: 425.75 GBP
============================================================

✅ Database seeding completed successfully!
```

## Customizing Test Data

Edit `backend/seed.py` to customize the test data:

### Add More Users

```python
TEST_USERS = [
    # Existing users...
    {
        "id": UUID("44444444-4444-4444-4444-444444444444"),
        "oauth_provider": "github",
        "oauth_user_id": "github_999999",
        "name": "Your Name",
        "email": "your.email@example.com"
    }
]
```

### Add More Payouts

```python
SAMPLE_PAYOUTS = [
    # Existing payouts...
    {
        "amount": "999.99",
        "currency": "USD",
        "status": PayoutStatus.COMPLETED,
        "days_ago": 0,
        "txn_id": "txn_custom_001"
    }
]
```

### Modify Amounts or Currencies

```python
# Large payout
{"amount": "10000.00", "currency": "USD", "status": PayoutStatus.PENDING, "days_ago": 0}

# Different currency
{"amount": "5000.00", "currency": "JPY", "status": PayoutStatus.COMPLETED, "days_ago": 1, "txn_id": "txn_jpy_001"}
```

## Database Operations

### View Seeded Data

```bash
# Connect to database
docker exec -it tymepay-db psql -U postgres -d tymepay

# Query users
SELECT id, name, oauth_provider FROM users;

# Query payouts by status
SELECT id, amount, currency, status FROM payouts WHERE status = 'pending';

# Query payouts by user
SELECT p.amount, p.currency, p.status, u.name 
FROM payouts p 
JOIN users u ON p.user_id = u.id 
ORDER BY p.created_at DESC;
```

### Clear Specific Data

```sql
-- Delete all payouts (keeps users)
DELETE FROM payouts;

-- Delete specific user's payouts
DELETE FROM payouts WHERE user_id = '00000000-0000-0000-0000-000000000000';

-- Clear everything
DELETE FROM payouts;
DELETE FROM users;
```

### Check Seeded Data

```bash
# Total payouts
curl http://localhost:8000/payouts | jq 'length'

# Specific payout
curl http://localhost:8000/payouts | jq '.[0]'
```

## Integration with Testing

The seed data is perfect for:

1. **Manual Testing**: Browse payouts in different states
2. **API Testing**: Use seeded IDs in your tests
3. **Frontend Development**: See realistic data in UI
4. **Demo Purposes**: Show working application with data

### Example Test with Seeded Data

```python
import requests

# Use seeded user ID
user_id = "11111111-1111-1111-1111-111111111111"

# Get all payouts for Alice
response = requests.get(f"http://localhost:8000/payouts")
payouts = response.json()

alice_payouts = [p for p in payouts if str(p['user_id']) == user_id]
print(f"Alice has {len(alice_payouts)} payouts")
```

## Troubleshooting

### "Module Not Found" Error

```bash
# Install dependencies in Docker
docker exec -it tymepay-backend pip install -r requirements.txt

# Or rebuild
./scripts/stop-dev.sh
./scripts/start-dev.sh
```

### Foreign Key Constraint Error

Make sure tables are created before seeding:

```bash
# Initialize database first
docker exec -it tymepay-backend python -m app.db.init_db

# Then seed
./scripts/seed-db.sh
```

### Can't Connect to Database

```bash
# Check if database container is running
docker ps | grep tymepay-db

# Check database logs
docker logs tymepay-db

# Restart services
./scripts/stop-dev.sh
./scripts/start-dev.sh
```

## Best Practices

1. **Seed After Fresh Start**: Always seed after creating a clean database
2. **Use --clear for Testing**: Start with fresh data when testing workflows
3. **Don't Seed in Production**: Only use in development/staging environments
4. **Customize for Your Needs**: Modify TEST_USERS and SAMPLE_PAYOUTS
5. **Version Control**: Keep seed script in git to share test data structure

## Related Files

- [`seed.py`](./seed.py) - Main seeding script
- [`app/db/init_db.py`](./app/db/init_db.py) - Database initialization
- [`app/models/`](./app/models/) - Data models
- [`scripts/seed-db.sh`](../scripts/seed-db.sh) - Shell wrapper

## Next Steps

After seeding:

1. **Test the API**: `./scripts/test-api.sh`
2. **View API Docs**: http://localhost:8000/docs
3. **Browse Data**: Connect to database or use API
4. **Start Development**: Use seeded data for testing

---

For more information:
- [API Documentation](./API.md)
- [Models Documentation](./MODELS.md)
- [Scripts README](../scripts/README.md)

