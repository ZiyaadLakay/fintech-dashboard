# TymePay API Documentation

Complete API reference for the TymePay backend service.

## Base URL

- **Development**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs` (Swagger UI)
- **Alternative Docs**: `http://localhost:8000/redoc` (ReDoc)

## Authentication

> 🚧 **Coming Soon**: OAuth2 authentication will be added. For now, endpoints are open.

## API Endpoints

### Health Check

#### `GET /health`

Check if the API is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "environment": "local"
}
```

---

## Payouts API

Manage payout requests.

### Create Payout

#### `POST /payouts`

Create a new payout request.

**Request Body:**
```json
{
  "amount": "100.00",
  "currency": "USD"
}
```

**Validation:**
- `amount`: Must be positive, max 10 digits, 2 decimal places
- `currency`: Exactly 3 uppercase letters (ISO 4217 code)

**Response:** `201 Created`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "00000000-0000-0000-0000-000000000000",
  "amount": "100.00",
  "currency": "USD",
  "status": "pending",
  "provider_txn_id": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/payouts \
  -H "Content-Type: application/json" \
  -d '{"amount": "100.00", "currency": "USD"}'
```

### List Payouts

#### `GET /payouts`

Get a paginated list of payouts.

**Query Parameters:**
- `page` (integer, default: 1, min: 1): Page number
- `page_size` (integer, default: 10, min: 1, max: 100): Items per page

**Response:** `200 OK`
```json
[
  {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "user_id": "00000000-0000-0000-0000-000000000000",
    "amount": "100.00",
    "currency": "USD",
    "status": "pending",
    "provider_txn_id": null,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

**Example:**
```bash
# Get first page (default)
curl http://localhost:8000/payouts

# Get page 2 with 20 items
curl "http://localhost:8000/payouts?page=2&page_size=20"
```

### Get Payout

#### `GET /payouts/{payout_id}`

Get details of a specific payout.

**Path Parameters:**
- `payout_id` (UUID): The payout ID

**Response:** `200 OK`
```json
{
  "id": "123e4567-e89b-12d3-a456-426614174000",
  "user_id": "00000000-0000-0000-0000-000000000000",
  "amount": "100.00",
  "currency": "USD",
  "status": "pending",
  "provider_txn_id": null,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Error Response:** `404 Not Found`
```json
{
  "detail": "Payout not found"
}
```

**Example:**
```bash
curl http://localhost:8000/payouts/123e4567-e89b-12d3-a456-426614174000
```

---

## Webhooks API

Receive payment status updates from payment providers.

### Payment Webhook

#### `POST /webhooks/payments`

Receive payment status updates from the payment provider.

**Headers:**
- `X-Webhook-Signature` (optional): HMAC signature for verification

**Request Body:**
```json
{
  "payout_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "completed",
  "transaction_id": "txn_abc123def456"
}
```

**Fields:**
- `payout_id` (string, required): UUID of the payout
- `status` (string, required): New status (pending, processing, completed, failed)
- `transaction_id` (string, optional): Provider's transaction ID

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

**Error Responses:**

`400 Bad Request` - Missing required fields:
```json
{
  "detail": "Missing required fields: payout_id and status"
}
```

`400 Bad Request` - Invalid status:
```json
{
  "detail": "Invalid status: xyz. Must be one of: pending, processing, completed, failed"
}
```

`404 Not Found` - Payout not found:
```json
{
  "detail": "Payout not found"
}
```

**Example:**
```bash
curl -X POST http://localhost:8000/webhooks/payments \
  -H "Content-Type: application/json" \
  -H "X-Webhook-Signature: abc123..." \
  -d '{
    "payout_id": "123e4567-e89b-12d3-a456-426614174000",
    "status": "completed",
    "transaction_id": "txn_abc123"
  }'
```

---

## Mock Provider API

Simulated external payment provider for testing.

### Process Payment

#### `POST /mock/payments`

Simulate payment processing by an external provider.

**Request Body:**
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
  "transaction_id": "txn_abc123def456",
  "status": "processing",
  "message": "Payment is being processed"
}
```

**Behavior:**
- 90% chance: Returns status "processing"
- 10% chance: Returns status "completed" (immediate completion)
- 10% chance: Returns 400 error (simulated validation error)

**Error Response:** `400 Bad Request`
```json
{
  "detail": "Insufficient funds in provider account"
}
```

Possible error messages (randomly simulated):
- "Insufficient funds in provider account"
- "Invalid beneficiary account"
- "Currency not supported"
- "Amount exceeds daily limit"

**Example:**
```bash
curl -X POST http://localhost:8000/mock/payments \
  -H "Content-Type: application/json" \
  -d '{
    "payout_id": "123e4567-e89b-12d3-a456-426614174000",
    "amount": "100.00",
    "currency": "USD"
  }'
```

### Mock Provider Health

#### `GET /mock/health`

Check mock provider status.

**Response:** `200 OK`
```json
{
  "status": "healthy",
  "provider": "Mock Payment Provider",
  "version": "1.0.0",
  "message": "This is a simulated payment provider for testing"
}
```

---

## Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request (validation error) |
| 401 | Unauthorized (invalid signature) |
| 404 | Not Found |
| 422 | Unprocessable Entity (Pydantic validation) |
| 500 | Internal Server Error |

---

## Data Models

### Payout Status

Payouts go through the following states:

```
pending → processing → completed
                    ↘ failed
```

- **pending**: Initial state, payout created
- **processing**: Payment provider is processing the payout
- **completed**: Payout successfully completed
- **failed**: Payout processing failed

---

## Complete Workflow Example

Here's a complete example of the payout workflow:

### 1. Create a Payout

```bash
PAYOUT=$(curl -X POST http://localhost:8000/payouts \
  -H "Content-Type: application/json" \
  -d '{"amount": "100.00", "currency": "USD"}' | jq -r '.id')

echo "Created payout: $PAYOUT"
```

### 2. Send to Mock Provider

```bash
curl -X POST http://localhost:8000/mock/payments \
  -H "Content-Type: application/json" \
  -d "{
    \"payout_id\": \"$PAYOUT\",
    \"amount\": \"100.00\",
    \"currency\": \"USD\"
  }"
```

### 3. Simulate Webhook (Provider → Backend)

```bash
curl -X POST http://localhost:8000/webhooks/payments \
  -H "Content-Type: application/json" \
  -d "{
    \"payout_id\": \"$PAYOUT\",
    \"status\": \"processing\",
    \"transaction_id\": \"txn_123456\"
  }"
```

### 4. Complete the Payout

```bash
curl -X POST http://localhost:8000/webhooks/payments \
  -H "Content-Type: application/json" \
  -d "{
    \"payout_id\": \"$PAYOUT\",
    \"status\": \"completed\",
    \"transaction_id\": \"txn_123456\"
  }"
```

### 5. Check Payout Status

```bash
curl http://localhost:8000/payouts/$PAYOUT
```

---

## Testing with Python

```python
import requests

BASE_URL = "http://localhost:8000"

# Create a payout
response = requests.post(
    f"{BASE_URL}/payouts",
    json={"amount": "100.00", "currency": "USD"}
)
payout = response.json()
print(f"Created payout: {payout['id']}")

# Send to mock provider
response = requests.post(
    f"{BASE_URL}/mock/payments",
    json={
        "payout_id": payout["id"],
        "amount": "100.00",
        "currency": "USD"
    }
)
provider_response = response.json()
print(f"Provider response: {provider_response}")

# Simulate webhook
response = requests.post(
    f"{BASE_URL}/webhooks/payments",
    json={
        "payout_id": payout["id"],
        "status": "completed",
        "transaction_id": provider_response["transaction_id"]
    }
)
webhook_response = response.json()
print(f"Webhook response: {webhook_response}")

# Get payout status
response = requests.get(f"{BASE_URL}/payouts/{payout['id']}")
final_payout = response.json()
print(f"Final status: {final_payout['status']}")
```

---

## Environment Variables

Required environment variables (see `.env.example`):

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret key for JWT tokens
- `WEBHOOK_SECRET`: Secret for webhook signature verification
- `ENVIRONMENT`: Current environment (local, dev, staging, production)

---

## Next Steps

1. **Add Authentication**: Implement OAuth2 flow
2. **Add User Context**: Associate payouts with authenticated users
3. **Add Background Tasks**: Async webhook triggering from mock provider
4. **Add Rate Limiting**: Prevent abuse
5. **Add Idempotency**: Prevent duplicate payouts
6. **Add Logging**: Structured logging with correlation IDs
7. **Add Metrics**: Track payout success rates, processing times
8. **Add Tests**: Unit and integration tests

---

## Related Documentation

- [Models Documentation](./MODELS.md) - Database models and schemas
- [Backend README](./BACKEND.md) - Project overview and setup
- [Docker Guide](./DOCKER.md) - Docker setup and usage
- [Quick Start](./QUICKSTART.md) - Get started quickly

---

## Support

For issues or questions:
1. Check the API documentation at http://localhost:8000/docs
2. Review the error message and status code
3. Check application logs: `docker logs tymepay-backend`
4. Verify database connectivity: `docker exec -it tymepay-db psql -U postgres -d tymepay`
