# 💸 TymePay — Fintech Payout Platform

Link to site : https://fintech-dashboard-coral.vercel.app/

A modern full-stack fintech application for secure OAuth login, payout creation, and real-time payment status tracking.

---

## Features

- **OAuth2 Authentication** (Google/GitHub with PKCE flow)
- **Payout Management** (create, track, and process payouts)
- **Mock Payment Provider** (simulates third-party payment processing)
- **Real-time Status Updates** (via webhooks)
- **Security & Observability** (input validation, webhook verification, structured logging)

---

## Quick Start

```bash
# Start everything (frontend + backend + database)
./scripts/start-dev.sh

# Access the application
# Frontend:  http://localhost:3000
# Backend:   http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

**That's it!** 🚀 See [Quick Start Guide](docs/QUICKSTART.md) for details.

---

## Tech Stack

- **Frontend:** React + TypeScript + Vite
- **Backend:** FastAPI + Python
- **Database:** PostgreSQL
- **ORM:** SQLModel / SQLAlchemy
- **Auth:** OAuth2 (Google/GitHub)
- **Deployment:** Docker + Docker Compose

---

## Documentation

### Getting Started
- **[Quick Start](docs/QUICKSTART.md)** - Get running in 5 minutes
- **[Docker Guide](docs/DOCKER.md)** - Docker setup and usage
- **[Scripts](docs/SCRIPTS.md)** - Helper scripts reference

### Development
- **[API Reference](docs/API.md)** - Complete API documentation
- **[Backend Guide](docs/BACKEND.md)** - Backend architecture and setup
- **[Database Models](docs/MODELS.md)** - Database schema and models
- **[Seeding Guide](docs/SEEDING.md)** - Populate test data

### Testing
- **[Postman Collection](docs/POSTMAN.md)** - API testing with Postman

### Deployment
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Deploy to production (Vercel + Render)

### Other
- **[Attributions](docs/ATTRIBUTIONS.md)** - Third-party resources and licenses

---

## Architecture

```
User Browser
    ↓
Frontend (React)
    ↓
Backend (FastAPI)
    ↓
PostgreSQL Database
    ↓
Mock Payment Provider
```

### Data Flow
1. User logs in via OAuth → stored in database
2. User creates payout → status: `pending`
3. Backend sends to mock provider → status: `processing`
4. Provider sends webhook → status: `completed` or `failed`
5. User sees real-time updates

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/payouts` | Create a payout |
| `GET` | `/payouts` | List payouts (paginated) |
| `POST` | `/webhooks/payments` | Receive status updates |
| `POST` | `/mock/payments` | Simulate payment processing |

See [API Reference](docs/API.md) for complete documentation.

---

## Available Scripts

```bash
./scripts/start-dev.sh   # Start all services
./scripts/stop-dev.sh    # Stop all services
./scripts/logs.sh        # View logs
./scripts/seed-db.sh     # Populate test data
./scripts/test-api.sh    # Run API tests
./scripts/clean.sh       # Clean up Docker
```

See [Scripts Guide](docs/SCRIPTS.md) for details.

---

## Testing

```bash
# Quick API test
curl http://localhost:8000/health

# Run full test suite
cd backend
python test_api.py

# Use Postman
# Import: backend/TymePay-API.postman_collection.json
```

See [Postman Guide](docs/POSTMAN.md) for testing instructions.

---

## Deployment

Deploy in 30 minutes:
- **Frontend:** Vercel (free tier available)
- **Backend:** Render (free tier available)
- **Database:** Render PostgreSQL

See [Deployment Guide](docs/DEPLOYMENT.md) for step-by-step instructions.

---

## License

MIT License - See LICENSE file for details.

---

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [shadcn/ui](https://ui.shadcn.com/)
- [Unsplash](https://unsplash.com)

See [Attributions](docs/ATTRIBUTIONS.md) for full list.
