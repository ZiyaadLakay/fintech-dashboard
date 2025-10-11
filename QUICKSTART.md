# 🚀 TymePay Quick Start Guide

Get TymePay running in under 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- That's it! 🎉

## Start Everything

```bash
# Clone the repository (if you haven't already)
cd fintech-dashboard

# Start all services (frontend + backend + database)
./scripts/start-dev.sh
```

Wait for the services to start up. You'll see output indicating when each service is ready.

## Access the Application

Once everything is running:

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **Alternative API Docs**: http://localhost:8000/redoc

## Test the Backend

```bash
# Health check
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","environment":"local"}
```

## Stop Everything

```bash
./scripts/stop-dev.sh
```

## What's Running?

The `start-dev.sh` script starts three Docker containers:

1. **PostgreSQL Database** (`tymepay-db`)
   - Port: 5432
   - User: postgres
   - Password: password
   - Database: tymepay

2. **FastAPI Backend** (`tymepay-backend`)
   - Port: 8000
   - Auto-reloads on code changes
   - Connects to the database automatically

3. **React Frontend** (`tymepay-frontend`)
   - Port: 3000
   - Auto-reloads on code changes
   - Connects to backend at http://localhost:8000

## Development Workflow

### Making Changes

Both frontend and backend support hot-reload:

- **Backend**: Edit files in `backend/app/` and changes will reload automatically
- **Frontend**: Edit files in `frontend/src/` and the browser will refresh

### View Logs

```bash
# View logs from all services
./scripts/logs.sh

# View logs from a specific service
docker logs tymepay-backend
docker logs tymepay-frontend
docker logs tymepay-db
```

### Database Access

Connect to PostgreSQL:

```bash
# Using psql
psql postgresql://postgres:password@localhost:5432/tymepay

# Using Docker exec
docker exec -it tymepay-db psql -U postgres -d tymepay
```

## Troubleshooting

### Port Already in Use

If you get an error about ports being in use:

```bash
# Stop any existing containers
./scripts/stop-dev.sh

# Clean up Docker resources
./scripts/clean.sh

# Try starting again
./scripts/start-dev.sh
```

### Database Connection Issues

If the backend can't connect to the database:

1. Wait a few more seconds (database takes time to initialize)
2. Check if the database container is healthy:
   ```bash
   docker ps
   ```
3. Restart the services:
   ```bash
   ./scripts/stop-dev.sh
   ./scripts/start-dev.sh
   ```

### Frontend Can't Connect to Backend

Ensure the backend is running and accessible:

```bash
curl http://localhost:8000/health
```

If you get a connection error, check the backend logs:

```bash
docker logs tymepay-backend
```

## Next Steps

- Explore the API documentation at http://localhost:8000/docs
- Check out the main [README.md](./README.md) for architecture details
- See [backend/README.md](./backend/README.md) for backend-specific documentation
- Review the project structure in the README files

## Manual Setup (Without Docker)

If you prefer to run services manually without Docker:

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your PostgreSQL connection string
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

**Note**: You'll need to have PostgreSQL installed and running separately.

