# Postman Testing

Test the TymePay API with Postman.

---

## Files

- `backend/TymePay-API.postman_collection.json` - API collection
- `backend/TymePay-API.postman_environment.json` - Environment variables

---

## Quick Start

### 1. Import into Postman

1. Open Postman
2. Click **Import**
3. Drag both files:
   - `TymePay-API.postman_collection.json`
   - `TymePay-API.postman_environment.json`
4. Select **TymePay Local** environment (top right)

### 2. Start Backend

```bash
./scripts/start-dev.sh
```

API: http://localhost:8000

### 3. Get Authenticated

Run **"Get Auth Token"** request:

```
POST /auth/token
```

Token automatically saved to environment.

### 4. Start Testing!

Try the **Complete Workflow** folder:
1. Get Token
2. Create Payout
3. Process Payout
4. Webhook - Processing
5. Webhook - Completed
6. Check Final Status

Run the entire folder with **Collection Runner**!

---

## Collection Structure

```
TymePay API/
├── Health/
│   ├── API Health Check
│   └── Mock Provider Health
├── Authentication/
│   └── Get Auth Token ⭐
├── Payouts/
│   ├── Create Payout
│   ├── List Payouts
│   └── Get Payout by ID
├── Webhooks/
│   ├── Payment Webhook - Processing
│   ├── Payment Webhook - Completed
│   └── Payment Webhook - Failed
└── Complete Workflow/ 🎯
    └── (All steps in order)
```

---

## Environment Variables

Auto-managed variables:

| Variable | Set By | Usage |
|----------|--------|-------|
| `base_url` | Pre-configured | API base URL |
| `token` | Get Auth Token | Authentication |
| `payout_id` | Create Payout | Payout operations |
| `transaction_id` | Process Payout | Transaction tracking |

Variables use `{{variable_name}}` syntax.

---

## Testing Scenarios

### Happy Path

1. Get token
2. Create payout (pending)
3. Process payout (processing)
4. Webhook completes (completed)

### Failed Payment

1. Get token
2. Create payout
3. Process payout
4. Send webhook with `"status": "failed"`

### Multiple Payouts

1. Get token
2. Create multiple payouts
3. List with pagination: `?page=1&page_size=10`

---

## Collection Runner

Run complete workflow automatically:

1. Right-click **Complete Workflow** folder
2. **Run folder**
3. **Run TymePay API**
4. Watch all requests execute! 🚀

---

## Troubleshooting

### Unauthorized Errors

- Run **Get Auth Token** first
- Check `token` variable is set
- Token expires after 7 days

### Payout Not Found

- Create a payout first
- Check `payout_id` variable
- Use same token for all requests

### Backend Not Responding

```bash
# Verify backend is running
./scripts/start-dev.sh
curl http://localhost:8000/health
```

### Variables Not Saving

- Select **TymePay Local** environment (top right)
- Check Console (View → Show Postman Console)

---

## API Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **API Reference:** [API.md](API.md)

---

## Example Request

```bash
# 1. Get Token
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "00000000-0000-0000-0000-000000000000"}'

# 2. Create Payout
curl -X POST http://localhost:8000/payouts \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"amount": "100.00", "currency": "USD"}'
```

But with Postman, all of this is automated! 🎉

---

[← Back to Documentation](README.md)
