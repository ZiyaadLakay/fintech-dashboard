# Backend Guide

FastAPI backend for TymePay fintech platform.

---

## Quick Start

### Docker (Recommended)

```bash
# Start backend + database
cd backend
docker compose up --build

# Or start entire stack from root
cd ..
./scripts/start-dev.sh
```

API available at: http://localhost:8000

---

## Manual Setup

### Prerequisites

- Python 3.9+
- PostgreSQL database

### Installation

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database URL
uvicorn app.main:app --reload
```

---

## Environment Variables

Required in `.env` file:

```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/tymepay
JWT_SECRET=your-secret-key
WEBHOOK_SECRET=your-webhook-secret
ENVIRONMENT=local
```

---

## Project Structure

```
backend/
├── app/
│   ├── main.py          # Application entry point
│   ├── core/            # Config, security, logging
│   ├── db/              # Database configuration
│   ├── models/          # Database models
│   ├── schemas/         # Pydantic schemas
│   ├── routes/          # API endpoints
│   └── utils/           # Utilities
├── requirements.txt     # Dependencies
└── seed.py             # Database seeding script
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/payouts` | Create payout |
| `GET` | `/payouts` | List payouts |
| `GET` | `/payouts/{id}` | Get payout |
| `POST` | `/webhooks/payments` | Webhook endpoint |
| `POST` | `/mock/payments` | Mock provider |

See [API Reference](API.md) for complete documentation.

---

## Database

### Initialize

Database tables are created automatically on startup.

Manual initialization:

```bash
python -m app.db.init_db
```

### Seed Test Data

```bash
# Seed database
python seed.py

# Clear and reseed
python seed.py --clear

# Only users
python seed.py --users-only
```

See [Seeding Guide](SEEDING.md) for details.

---

## Testing

### API Tests

```bash
# Make sure backend is running
python test_api.py
```

### Health Check

```bash
curl http://localhost:8000/health
```

---

## API Documentation

Interactive documentation:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Development

### Hot Reload

Changes to `backend/app/` automatically reload the server.

### View Logs

```bash
# Docker
docker logs tymepay-backend

# Local
# Logs output to console
```

### Database Access

```bash
# Docker
docker exec -it tymepay-db psql -U postgres -d tymepay

# Local
psql postgresql://postgres:password@localhost:5432/tymepay
```

---

## Next Steps

- Review [API Reference](API.md)
- Understand [Database Models](MODELS.md)
- Import [Postman Collection](POSTMAN.md)
- Deploy with [Deployment Guide](DEPLOYMENT.md)

---

[← Back to Documentation](README.md)
