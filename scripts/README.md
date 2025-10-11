# Docker Scripts

Helper scripts to manage the TymePay Docker environment.

## Available Scripts

### `start-dev.sh`
Starts the complete development environment (frontend + backend + database) with hot reloading enabled.

```bash
./scripts/start-dev.sh
```

**Services started:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- PostgreSQL: localhost:5432

### `stop-dev.sh`
Stops the running development environment (all services).

```bash
./scripts/stop-dev.sh
```

### `test-api.sh`
Runs API tests against the running backend.

```bash
./scripts/test-api.sh
```

**Note:** Backend must be running first (`./scripts/start-dev.sh`)

This script will:
- Check if the backend is accessible
- Automatically detect if running in Docker or locally
- Install required dependencies if needed
- Run the complete API test suite

### `seed-db.sh`
Seeds the database with test data (users and payouts).

```bash
# Seed with test data
./scripts/seed-db.sh

# Clear all data and reseed
./scripts/seed-db.sh --clear

# Only create users (no payouts)
./scripts/seed-db.sh --users-only
```

**Note:** Backend must be running first.

This creates:
- 4 test users (different OAuth providers)
- 12+ sample payouts (pending, processing, completed, failed)
- Multiple currencies (USD, EUR, GBP)
- Payouts distributed across different dates

### `logs.sh`
View real-time logs from the development environment.

```bash
./scripts/logs.sh
```

### `clean.sh`
Cleans up Docker resources (containers, volumes, and dangling images).

```bash
./scripts/clean.sh
```

## Quick Start

1. Make sure Docker is installed and running on your machine
2. Start all services:
   ```bash
   ./scripts/start-dev.sh
   ```
3. Access the applications:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
4. Test the API:
   ```bash
   ./scripts/test-api.sh
   ```
5. Make changes to your code - they will hot reload automatically!

## Typical Workflow

```bash
# 1. Start all services
./scripts/start-dev.sh

# 2. In a new terminal, seed the database with test data
./scripts/seed-db.sh

# 3. Test the API
./scripts/test-api.sh

# 4. View logs (optional)
./scripts/logs.sh

# 5. When done, stop services
./scripts/stop-dev.sh

# 6. Clean up (optional)
./scripts/clean.sh
```

## Notes

- All scripts should be run from the project root directory
- Hot reloading is enabled in development mode for both frontend and backend
- Changes to source files will automatically refresh
- Backend changes trigger uvicorn reload
- Frontend changes trigger Vite HMR (Hot Module Replacement)
- Database data persists in a Docker volume between restarts

## Troubleshooting

### Rebuild containers after dependency changes

If you modify `requirements.txt` or `package.json`:

```bash
./scripts/stop-dev.sh
./scripts/start-dev.sh  # Automatically rebuilds with --build flag
```

### View specific service logs

```bash
docker logs tymepay-backend    # Backend logs
docker logs tymepay-frontend   # Frontend logs
docker logs tymepay-db         # Database logs
```

### Connect to database

```bash
docker exec -it tymepay-db psql -U postgres -d tymepay
```

### Run commands in backend container

```bash
docker exec -it tymepay-backend python -m app.db.init_db  # Initialize DB
docker exec -it tymepay-backend pip list                   # List packages
```

