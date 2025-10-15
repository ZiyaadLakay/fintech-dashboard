# Quick Start Guide

Get TymePay running in 5 minutes.

---

## Prerequisites

- Docker and Docker Compose
- That's it! 🎉

---

## Start Everything

```bash
# Navigate to project directory
cd fintech-dashboard

# Start all services
./scripts/start-dev.sh
```

Wait 30-60 seconds for services to start.

---

## Access the Application

- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

## Verify Backend

```bash
curl http://localhost:8000/health
# Expected: {"status":"healthy","environment":"local"}
```

---

## Stop Everything

```bash
./scripts/stop-dev.sh
```

---

## What's Running?

Three Docker containers:

1. **PostgreSQL** (port 5432) - Database
2. **FastAPI** (port 8000) - Backend API
3. **React** (port 3000) - Frontend UI

All services support hot-reload - changes auto-refresh!

---

## Development

### View Logs

```bash
# All services
./scripts/logs.sh

# Specific service
docker logs tymepay-backend
docker logs tymepay-frontend
docker logs tymepay-db
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it tymepay-db psql -U postgres -d tymepay
```

### Add Test Data

```bash
./scripts/seed-db.sh
```

---

## Troubleshooting

### Port Already in Use

```bash
./scripts/stop-dev.sh
./scripts/clean.sh
./scripts/start-dev.sh
```

### Database Connection Issues

Wait 30 more seconds (database takes time to initialize), then:

```bash
docker ps  # Check if tymepay-db is running
```

### Frontend Can't Connect

```bash
# Verify backend is running
curl http://localhost:8000/health

# Check logs
docker logs tymepay-backend
```

---

## Next Steps

- Explore [API Documentation](http://localhost:8000/docs)
- Read [Backend Guide](BACKEND.md)
- Check [Scripts Reference](SCRIPTS.md)
- Review [API Reference](API.md)

---

## Manual Setup (No Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your PostgreSQL URL
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

**Note:** Requires PostgreSQL installed separately.

---

[← Back to Documentation](README.md)
