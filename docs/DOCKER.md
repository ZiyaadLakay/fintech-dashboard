# Docker Guide

Docker configuration for TymePay development environment.

---

## Architecture

```
┌─────────────────────────────┐
│   TymePay Docker Stack      │
├─────────────────────────────┤
│                             │
│  Frontend (React/Vite)      │
│  Port 3000                  │
│         ↓                   │
│  Backend (FastAPI)          │
│  Port 8000                  │
│         ↓                   │
│  PostgreSQL Database        │
│  Port 5432                  │
│                             │
└─────────────────────────────┘
```

---

## Services

### 1. PostgreSQL (`db`)

- **Image:** postgres:15-alpine
- **Port:** 5432
- **Credentials:** postgres / password
- **Database:** tymepay
- **Volume:** Persistent storage

### 2. Backend (`backend`)

- **Image:** Python 3.11 Slim
- **Port:** 8000
- **Features:** Hot reload, auto-connects to database

### 3. Frontend (`frontend`)

- **Image:** Node 18 Alpine
- **Port:** 3000
- **Features:** Hot reload (Vite HMR)

---

## Usage

### Start All Services

```bash
# From project root
./scripts/start-dev.sh

# Or manually
docker compose up --build
```

### Stop Services

```bash
./scripts/stop-dev.sh

# Or manually
docker compose down
```

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
```

### Execute Commands

```bash
# Backend - Python shell
docker exec -it tymepay-backend python

# Database - psql
docker exec -it tymepay-db psql -U postgres -d tymepay

# Frontend - npm
docker exec -it tymepay-frontend npm run lint
```

---

## Development Features

### Hot Reload

- **Backend:** Changes to `backend/app/**/*.py` auto-reload
- **Frontend:** Changes to `frontend/src/**/*` trigger Vite HMR

### Volume Mounts

Source code mounted for hot reload:

```yaml
# Backend
- ./backend/app:/app/app

# Frontend
- ./frontend/src:/app/src
```

### Database Persistence

Data persists in named volume:

```yaml
volumes:
  postgres_data:  # Survives restarts
```

---

## Environment Variables

### Backend (.env)

```bash
DATABASE_URL=postgresql://postgres:password@db:5432/tymepay
JWT_SECRET=supersecretkey
WEBHOOK_SECRET=mywebhooksecret
ENVIRONMENT=local
```

### Frontend

```bash
VITE_API_URL=http://localhost:8000
```

---

## Troubleshooting

### Port Conflicts

```bash
# Check what's using ports
lsof -i :3000
lsof -i :8000
lsof -i :5432

# Or change ports in docker-compose.yml
```

### Database Not Ready

Backend waits for database health check. If issues persist:

```bash
docker compose restart
```

### Changes Not Reflected

```bash
# Rebuild without cache
docker compose build --no-cache

# Or clean rebuild
docker compose down -v
docker compose up --build
```

### Start Fresh

```bash
# Remove all data
docker compose down -v

# Restart
docker compose up --build
```

---

## Production Considerations

For production deployment:

1. **Use secrets management** - Not .env files
2. **Use managed database** - Not container
3. **Remove hot reload** - Use production builds
4. **Add reverse proxy** - Nginx for routing
5. **Configure health checks** - Proper monitoring
6. **Add resource limits** - CPU and memory
7. **Security scan images** - Vulnerability scanning

---

[← Back to Documentation](README.md)
