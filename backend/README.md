# TymePay Backend

A FastAPI-based backend service for TymePay, a fintech payment platform.

## Setup

### Prerequisites

- Python 3.9 or higher
- PostgreSQL database

### Installation

1. Clone the repository and navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your actual configuration values
```

### Environment Variables

The application uses the following environment variables (see `.env.example`):

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret key for JWT token generation
- `WEBHOOK_SECRET`: Secret key for webhook verification
- `ENVIRONMENT`: Current environment (local, dev, staging, production)

## Running the Application

### Docker (Recommended)

The easiest way to run the backend with a PostgreSQL database:

```bash
# From the backend directory
docker compose up --build

# Or from the root directory to run the entire stack (frontend + backend + database)
cd ..
./scripts/start-dev.sh
```

The API will be available at `http://localhost:8000`

### Development Mode (Local)

Start the FastAPI development server with auto-reload:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

**Note**: On startup, the application will:
- Load configuration from `.env` file
- Display the current environment
- Initialize the database and create all tables automatically

### API Documentation

Once the server is running, you can access:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Health Check

The `/health` endpoint provides a simple health check to verify that the service is running:

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "environment": "local"
}
```

This endpoint can be used by monitoring tools, load balancers, and container orchestration platforms to verify service availability. It also returns the current environment for easy identification.

## Project Structure

```
backend/
├── app/
│   ├── main.py          # FastAPI application entry point
│   ├── core/            # Core functionality (config, security, logging)
│   ├── db/              # Database configuration and initialization
│   ├── models/          # SQLModel database models
│   ├── schemas/         # Pydantic schemas for request/response
│   ├── routes/          # API route handlers
│   └── utils/           # Utility functions
├── requirements.txt     # Python dependencies
├── .env.example        # Example environment variables
└── README.md           # This file
```

## API Endpoints

The backend provides the following API endpoints:

### Payouts
- `POST /payouts` - Create a new payout
- `GET /payouts` - List payouts (paginated)
- `GET /payouts/{id}` - Get specific payout

### Webhooks
- `POST /webhooks/payments` - Receive payment status updates

### Mock Provider
- `POST /mock/payments` - Simulate payment processing
- `GET /mock/health` - Mock provider health check

See [API.md](./API.md) for complete API documentation with examples.

## Development

### Database Management

#### Initialize Database

Creates tables (happens automatically on startup):

```bash
python -m app.db.init_db
```

#### Seed Database

Populate with test data for development:

```bash
# Seed with test data
python seed.py

# Clear existing data and reseed
python seed.py --clear

# Only create users (no payouts)
python seed.py --users-only
```

Or use the script (works with Docker or local):

```bash
./scripts/seed-db.sh
./scripts/seed-db.sh --clear
```

**Test Data Created:**
- 4 test users (Google, GitHub, test providers)
- 12+ sample payouts across all statuses
- Multiple currencies (USD, EUR, GBP)
- Realistic timestamps (distributed over 10 days)

### Running Tests

#### Automated API Tests

Run the test script to verify all endpoints:

```bash
# Make sure the backend is running first
python test_api.py
```

This will test:
- Health check endpoint
- Payout creation and retrieval
- Mock provider integration
- Webhook processing
- Complete payout workflow

#### Unit Tests

```bash
pytest
```

