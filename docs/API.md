# API Reference

Complete API documentation for TymePay backend.

---

## Base URL

- **Development:** http://localhost:8000
- **Swagger Docs:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Authentication

OAuth2 authentication with JWT tokens (7-day expiry).

### Get Token

```bash
POST /auth/token
{
  "user_id": "00000000-0000-0000-0000-000000000000"
}
```

**Response:**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": { ... }
}
```

Use token in subsequent requests:
```bash
Authorization: Bearer eyJ...
```

---

## Endpoints

### Health Check

**`GET /health`**

Check API status.

```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "environment": "local"
}
```

---

### Create Payout

**`POST /payouts`**

Create a new payout request.

**Request:**
```json
{
  "amount": "100.00",
  "currency": "USD"
}
```

**Validation:**
- `amount`: Positive, max 10 digits, 2 decimals
- `currency`: 3 uppercase letters (ISO 4217)

**Response:** `201 Created`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "00000000-0000-0000-0000-000000000000",
  "amount": "100.00",
  "currency": "USD",
  "status": "pending",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### List Payouts

**`GET /payouts?page=1&page_size=10`**

Get paginated list of payouts.

**Query Parameters:**
- `page` (default: 1) - Page number
- `page_size` (default: 10, max: 100) - Items per page

**Response:** `200 OK`
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "amount": "100.00",
    "currency": "USD",
    "status": "pending",
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

---

### Get Payout

**`GET /payouts/{payout_id}`**

Get specific payout details.

**Response:** `200 OK` or `404 Not Found`

---

### Payment Webhook

**`POST /webhooks/payments`**

Receive payment status updates.

**Headers:**
- `X-Webhook-Signature` (optional) - HMAC signature

**Request:**
```json
{
  "payout_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "transaction_id": "txn_abc123"
}
```

**Valid Statuses:**
- `pending` - Initial state
- `processing` - Payment in progress
- `completed` - Successfully completed
- `failed` - Payment failed

**Response:** `200 OK`
```json
{
  "success": true,
  "message": "Webhook processed successfully",
  "payout_id": "123e4567-e89b-12d3-a456-426614174000",
  "old_status": "pending",
  "new_status": "completed"
}
```

---

### Mock Payment Provider

**`POST /mock/payments`**

Simulate payment processing.

**Request:**
```json
{
  "payout_id": "123e4567-e89b-12d3-a456-426614174000",
  "amount": "100.00",
  "currency": "USD"
}
```

**Response:** `200 OK`
```json
{
  "success": true,
  "transaction_id": "txn_abc123",
  "status": "processing",
  "message": "Payment is being processed"
}
```

**Behavior:**
- 90% chance: Returns `processing`
- 10% chance: Returns `completed`
- 10% chance: Returns error (400)

---

## Status Flow

Payout lifecycle:

```
pending → processing → completed
                    ↘ failed
```

---

## Complete Workflow Example

```bash
# 1. Create payout
PAYOUT=$(curl -X POST http://localhost:8000/payouts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{"amount": "100.00", "currency": "USD"}' | jq -r '.id')

# 2. Process with mock provider
curl -X POST http://localhost:8000/mock/payments \
  -H "Content-Type: application/json" \
  -d "{\"payout_id\": \"$PAYOUT\", \"amount\": \"100.00\", \"currency\": \"USD\"}"

# 3. Simulate webhook (provider → backend)
curl -X POST http://localhost:8000/webhooks/payments \
  -H "Content-Type: application/json" \
  -d "{\"payout_id\": \"$PAYOUT\", \"status\": \"processing\", \"transaction_id\": \"txn_123\"}"

# 4. Complete payment
curl -X POST http://localhost:8000/webhooks/payments \
  -H "Content-Type: application/json" \
  -d "{\"payout_id\": \"$PAYOUT\", \"status\": \"completed\", \"transaction_id\": \"txn_123\"}"

# 5. Check status
curl http://localhost:8000/payouts/$PAYOUT \
  -H "Authorization: Bearer TOKEN"
```

---

## Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 401 | Unauthorized |
| 404 | Not Found |
| 422 | Validation Error |
| 500 | Server Error |

---

## Python Example

```python
import requests

BASE_URL = "http://localhost:8000"

# Get token
response = requests.post(f"{BASE_URL}/auth/token",
    json={"user_id": "00000000-0000-0000-0000-000000000000"})
token = response.json()["access_token"]

# Create payout
response = requests.post(f"{BASE_URL}/payouts",
    headers={"Authorization": f"Bearer {token}"},
    json={"amount": "100.00", "currency": "USD"})
payout = response.json()

print(f"Created payout: {payout['id']}, status: {payout['status']}")
```

---

## Next Steps

- Import [Postman Collection](POSTMAN.md)
- Review [Database Models](MODELS.md)
- Check [Backend Guide](BACKEND.md)

---

[← Back to Documentation](README.md)
