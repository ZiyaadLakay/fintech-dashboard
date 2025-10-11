# 🐳 Docker Setup for TymePay

This document explains the Docker configuration for the TymePay project.

## Architecture

The project uses Docker Compose to orchestrate three services:

```
┌─────────────────────────────────────────┐
│         TymePay Stack                   │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐   ┌──────────────┐  │
│  │   Frontend   │   │   Backend    │  │
│  │  React/Vite  │◄──┤   FastAPI    │  │
│  │   Port 3000  │   │   Port 8000  │  │
│  └──────────────┘   └──────┬───────┘  │
│                             │          │
│                      ┌──────▼───────┐  │
│                      │  PostgreSQL  │  │
│                      │   Port 5432  │  │
│                      └──────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

## Files

### Root Level
- **`docker-compose.yml`**: Orchestrates all three services (recommended)
- **`.dockerignore`**: Excludes unnecessary files from Docker context

### Backend
- **`backend/Dockerfile`**: Python 3.11 image with FastAPI
- **`backend/docker-compose.yml`**: Backend + database only
- **`backend/.dockerignore`**: Backend-specific ignore rules
- **`backend/.env`**: Environment variables (not in git)

### Frontend
- **`frontend/Dockerfile`**: Node 18 image with Vite
- **`frontend/docker-compose.yml`**: Frontend only (original)

## Services

### 1. PostgreSQL Database (`db`)
- **Image**: `postgres:15-alpine`
- **Port**: 5432
- **Credentials**:
  - User: `postgres`
  - Password: `password`
  - Database: `tymepay`
- **Volume**: `postgres_data` (persistent storage)
- **Health Check**: Runs `pg_isready` every 10 seconds

### 2. Backend API (`backend`)
- **Base Image**: Python 3.11 Slim
- **Port**: 8000
- **Features**:
  - Hot reload enabled (`uvicorn --reload`)
  - Source code mounted as volume
  - Depends on database health check
- **Environment Variables**:
  - `DATABASE_URL`: Points to `db` service
  - `JWT_SECRET`, `WEBHOOK_SECRET`, `ENVIRONMENT`

### 3. Frontend (`frontend`)
- **Base Image**: Node 18 Alpine
- **Port**: 3000
- **Features**:
  - Hot reload enabled (Vite HMR)
  - Source code mounted as volume
  - Polling enabled for file watching
- **Environment Variables**:
  - `NODE_ENV=development`
  - `VITE_API_URL=http://localhost:8000`

## Usage

### Start Everything
```bash
# From project root
./scripts/start-dev.sh

# Or manually
docker compose up --build
```

### Start Individual Services
```bash
# Backend + Database only
cd backend
docker compose up --build

# Frontend only
cd frontend
docker compose up --build
```

### Stop Services
```bash
# Graceful shutdown
./scripts/stop-dev.sh

# Or manually
docker compose down

# With volume cleanup
docker compose down -v
```

### View Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db
```

### Execute Commands in Containers
```bash
# Backend - Python shell
docker exec -it tymepay-backend python

# Database - psql
docker exec -it tymepay-db psql -U postgres -d tymepay

# Frontend - npm commands
docker exec -it tymepay-frontend npm run lint
```

## Development Features

### Hot Reload
Both frontend and backend support hot reload:

- **Backend**: Changes to `backend/app/**/*.py` trigger uvicorn reload
- **Frontend**: Changes to `frontend/src/**/*` trigger Vite HMR

### Volume Mounts
Source code is mounted as volumes for hot reload:

```yaml
# Backend
- ./backend/app:/app/app

# Frontend
- ./frontend/src:/app/src
- ./frontend/index.html:/app/index.html
- ./frontend/vite.config.ts:/app/vite.config.ts
```

### Database Persistence
PostgreSQL data is persisted in a named volume:

```yaml
volumes:
  postgres_data:  # Survives container restarts
```

## Environment Variables

### Backend (.env)
```bash
DATABASE_URL=postgresql://postgres:password@db:5432/tymepay
JWT_SECRET=supersecretkey
WEBHOOK_SECRET=mywebhooksecret
ENVIRONMENT=local
```

### Frontend (optional)
```bash
VITE_API_URL=http://localhost:8000
```

## Networking

All services are on the same Docker network (`app-network`):

```yaml
networks:
  app-network:
    driver: bridge
```

This allows services to communicate using service names:
- Backend connects to database at `db:5432`
- Frontend connects to backend at `backend:8000` (internal) or `localhost:8000` (from host)

## Troubleshooting

### Port Conflicts
If ports are in use:
```bash
# Check what's using the ports
lsof -i :3000
lsof -i :8000
lsof -i :5432

# Stop conflicting services or change ports in docker-compose.yml
```

### Database Not Ready
Backend waits for database health check:
```yaml
depends_on:
  db:
    condition: service_healthy
```

If issues persist:
```bash
# Check database health
docker inspect tymepay-db | grep Health -A 10

# Restart services
docker compose restart
```

### Volume Issues
If changes aren't reflected:
```bash
# Rebuild without cache
docker compose build --no-cache

# Clean rebuild
docker compose down -v
docker compose up --build
```

### Database Persistence
To start fresh:
```bash
# Remove volume (deletes all data)
docker compose down -v

# Restart
docker compose up --build
```

## Production Considerations

For production deployment, update:

1. **Environment Variables**: Use secrets management
2. **Database**: Use managed PostgreSQL (not container)
3. **Remove Hot Reload**: Use production builds
4. **Add Nginx**: Reverse proxy for routing
5. **Health Checks**: Configure proper health endpoints
6. **Resource Limits**: Add CPU and memory limits
7. **Security**: Update passwords, use SSL, scan images

Example production database:
```yaml
DATABASE_URL=postgresql://user:pass@production-db.example.com:5432/tymepay
ENVIRONMENT=production
```

## Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI in Containers](https://fastapi.tiangolo.com/deployment/docker/)
- [Vite Docker Setup](https://vitejs.dev/guide/)
- Main README: [../README.md](../README.md)
- Quick Start: [QUICKSTART.md](./QUICKSTART.md)

