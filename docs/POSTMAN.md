# TymePay API - Postman Collection

Quick guide for testing the TymePay API with Postman.

## 📦 Files

- `TymePay-API.postman_collection.json` - Complete API collection
- `TymePay-API.postman_environment.json` - Environment variables for local development

## 🚀 Quick Start

### 1. Import into Postman

1. Open Postman
2. Click **Import** button (top left)
3. Drag & drop both files:
   - `TymePay-API.postman_collection.json`
   - `TymePay-API.postman_environment.json`
4. Select the **TymePay Local** environment (top right dropdown)

### 2. Start the Backend

Make sure your backend is running:

```bash
cd backend
docker-compose up
```

The API should be available at `http://localhost:8000`

### 3. Get Authenticated

Run the **"Get Auth Token"** request in the Authentication folder:

```
POST /auth/token
```

This will automatically:
- Get a JWT token for the test user
- Save the token to your environment
- Use it for all subsequent requests

### 4. Start Testing!

You're ready to test all endpoints. Try these common workflows:

#### Simple Flow
1. Create a payout → `POST /payouts`
2. View your payouts → `GET /payouts`
3. Process the payout → `POST /payouts/{id}/process`
4. Simulate webhook → `POST /webhooks/payments`
5. Check status → `GET /payouts/{id}`

#### Complete Workflow
Use the **"Complete Workflow"** folder - it has all steps in order:
1. Get Token
2. Create Payout
3. Process Payout
4. Webhook - Processing
5. Webhook - Completed
6. Check Final Status

You can run this entire workflow using Postman's **Collection Runner**!

## 📋 Collection Structure

```
TymePay API/
├── Health/
│   ├── API Health Check
│   └── Mock Provider Health
├── Authentication/
│   ├── Get Auth Token ⭐ (Start here!)
│   ├── OAuth2 Token (Form)
│   ├── Get Current User
│   ├── Validate Token
│   └── Logout
├── Payouts/
│   ├── Create Payout
│   ├── List Payouts
│   ├── Get Payout by ID
│   └── Process Payout
├── Webhooks/
│   ├── Payment Webhook - Processing
│   ├── Payment Webhook - Completed
│   └── Payment Webhook - Failed
├── Mock Provider/
│   └── Process Payment (Mock)
└── Complete Workflow/ 🎯 (Run all steps in order)
    ├── 1. Get Token
    ├── 2. Create Payout
    ├── 3. Process Payout
    ├── 4. Webhook - Processing
    ├── 5. Webhook - Completed
    └── 6. Check Final Status
```

## 🔑 Environment Variables

The collection uses these environment variables (automatically managed):

| Variable | Description | Set By |
|----------|-------------|--------|
| `base_url` | API base URL | Pre-configured |
| `token` | JWT authentication token | Auto-saved from login |
| `user_id` | Current user ID | Auto-saved from login |
| `payout_id` | Last created payout ID | Auto-saved from create payout |
| `transaction_id` | Provider transaction ID | Auto-saved from process |
| `payout_amount` | Payout amount | Auto-saved |
| `payout_currency` | Payout currency | Auto-saved |

**Note:** You don't need to manually set these - the test scripts handle it automatically! ✨

## 💡 Tips

### Auto-Save Variables
All key values are automatically saved to your environment:
- Create a payout → `payout_id` is saved
- Get auth token → `token` and `user_id` are saved
- Process payout → `transaction_id` is saved

### Using Variables
Variables are used with `{{variable_name}}`:
```
GET {{base_url}}/payouts/{{payout_id}}
Authorization: Bearer {{token}}
```

### Collection Runner
To run the complete workflow automatically:
1. Right-click on **"Complete Workflow"** folder
2. Select **"Run folder"**
3. Click **"Run TymePay API"**
4. Watch all requests execute in sequence! 🚀

### Test Scripts
Check the **Console** (bottom) to see helpful logs:
- ✓ Step 1: Token obtained
- ✓ Step 2: Payout created: abc-123...
- ✓ Step 3: Payout sent to provider
- etc.

## 🧪 Testing Scenarios

### Happy Path
1. Get token
2. Create payout (status: pending)
3. Process payout → provider (status: pending → processing)
4. Webhook completes it (status: completed)

### Failed Payment
1. Get token
2. Create payout
3. Process payout
4. Send webhook with `"status": "failed"`

### Multiple Payouts
1. Get token
2. Create multiple payouts (run Create Payout multiple times)
3. List payouts with pagination: `?page=1&page_size=10`

### Mock Provider Behavior
The mock provider randomly returns:
- 90% chance: `"processing"` status
- 10% chance: `"completed"` status immediately
- 10% chance: Error (insufficient funds, etc.)

## 🔐 Authentication

Two auth methods available:

### 1. Simple Token (Recommended for Testing)
```json
POST /auth/token
{
  "user_id": "00000000-0000-0000-0000-000000000000"
}
```

### 2. OAuth2 Form (Compatible with OAuth2 spec)
```
POST /auth/token/oauth2
Content-Type: application/x-www-form-urlencoded

username=test@example.com&password=any_password
```

Both return a JWT token that's valid for 7 days.

## 📊 Payout Statuses

Payouts follow this lifecycle:

```
pending → processing → completed
                    ↘ failed
```

- **pending**: Just created, not sent to provider yet
- **processing**: Sent to provider, being processed
- **completed**: Successfully paid out ✓
- **failed**: Payment failed ✗

## 🐛 Troubleshooting

### "Unauthorized" errors
- Make sure you ran **"Get Auth Token"** first
- Check that the `token` variable is set (look in environment)
- Token expires after 7 days - get a new one

### "Payout not found"
- Make sure you created a payout first
- Check the `payout_id` variable is set
- Payouts are user-specific - use the same token

### Backend not responding
- Make sure backend is running: `docker-compose up`
- Check the URL: `http://localhost:8000`
- Verify with Health Check endpoint

### Variables not saving
- Make sure **TymePay Local** environment is selected (top right)
- Check the Console (View → Show Postman Console) for errors

## 🌐 API Documentation

For more details, check:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **API Docs**: [API.md](./API.md)

## 📝 Example Request Flow

Here's what a typical request looks like:

```bash
# 1. Get Token
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{"user_id": "00000000-0000-0000-0000-000000000000"}'

# Response: {"access_token": "eyJ...", "user": {...}}

# 2. Create Payout (use token from step 1)
curl -X POST http://localhost:8000/payouts \
  -H "Authorization: Bearer eyJ..." \
  -H "Content-Type: application/json" \
  -d '{"amount": "100.00", "currency": "USD"}'

# Response: {"id": "abc-123...", "status": "pending", ...}

# 3. Process Payout
curl -X POST http://localhost:8000/payouts/abc-123.../process \
  -H "Authorization: Bearer eyJ..."

# Response: {"transaction_id": "txn_...", "status": "processing"}
```

But with Postman, all of this is automated! 🎉

## 🎯 What's Next?

After testing with Postman:
1. Try the frontend UI (see main README)
2. Explore the API docs at http://localhost:8000/docs
3. Check the backend logs: `docker logs tymepay-backend`
4. Build your own integrations!

---

Happy testing! 🚀

For issues or questions, check:
- Main README: [../README.md](../README.md)
- API Documentation: [API.md](./API.md)
- Backend README: [BACKEND.md](./BACKEND.md)

