# Database Seeding

Populate your database with test data for development.

---

## Quick Start

```bash
# Seed database
./scripts/seed-db.sh

# Clear and reseed
./scripts/seed-db.sh --clear

# Only create users
./scripts/seed-db.sh --users-only
```

---

## Using Python Directly

```bash
cd backend
python seed.py                  # Seed database
python seed.py --clear          # Clear and reseed
python seed.py --users-only     # Only create users
```

---

## What Gets Created

### Users (4)

| Name | Email | Provider | Use Case |
|------|-------|----------|----------|
| Test User | test@example.com | Google | Default testing |
| Alice Johnson | alice@gmail.com | Google | Additional user |
| Bob Smith | bob@github.com | GitHub | GitHub OAuth |
| Carol White | carol@github.com | GitHub | Additional user |

### Payouts (12+)

Sample payouts with:
- **Statuses:** pending, processing, completed, failed
- **Currencies:** USD, EUR, GBP, ZAR
- **Amounts:** $10 - $1000
- **Dates:** Distributed over last 10 days

---

## Command Options

### `--clear`

Deletes all existing data before seeding.

```bash
python seed.py --clear
```

⚠️ **Warning:** Deletes all payouts and users!

### `--users-only`

Creates only users, no payouts.

```bash
python seed.py --users-only
```

### `--payouts-only`

Creates only payouts (requires existing users).

```bash
python seed.py --payouts-only
```

---

## Verification

### Check Users

```bash
docker exec -it tymepay-db psql -U postgres -d tymepay \
  -c "SELECT name, email, oauth_provider FROM \"user\";"
```

### Check Payouts

```bash
docker exec -it tymepay-db psql -U postgres -d tymepay \
  -c "SELECT amount, currency, status FROM payout LIMIT 5;"
```

---

## Testing with Seeded Data

### Get Auth Token

```bash
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "00000000-0000-0000-0000-000000000000"}'
```

### List Payouts

```bash
curl http://localhost:8000/payouts \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## Troubleshooting

### Connection Refused

**Solution:** Ensure backend is running:

```bash
docker ps  # Check tymepay-db is running
./scripts/start-dev.sh
```

### Duplicate Key Error

**Solution:** Use `--clear` flag:

```bash
python seed.py --clear
```

### Module Not Found

**Solution:** Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Best Practices

1. **Seed after migrations** - Always seed after schema changes
2. **Use --clear for tests** - Start with clean data
3. **Keep data realistic** - Use realistic amounts and dates
4. **Don't commit custom seeds** - Keep seed.py generic

---

## Production Warning

⚠️ **NEVER run seed scripts in production!**

- Uses test accounts and hardcoded data
- May delete existing data with `--clear`
- For production, use proper migrations and user registration

---

[← Back to Documentation](README.md)
