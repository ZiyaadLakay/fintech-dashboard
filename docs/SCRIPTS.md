# Helper Scripts

Scripts for managing the TymePay development environment.

---

## Available Scripts

### `start-dev.sh`

Start all services (frontend + backend + database).

```bash
./scripts/start-dev.sh
```

**Services:**
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Database: localhost:5432

---

### `stop-dev.sh`

Stop all services.

```bash
./scripts/stop-dev.sh
```

---

### `logs.sh`

View real-time logs.

```bash
./scripts/logs.sh
```

---

### `seed-db.sh`

Populate database with test data.

```bash
# Seed database
./scripts/seed-db.sh

# Clear and reseed
./scripts/seed-db.sh --clear

# Only create users
./scripts/seed-db.sh --users-only
```

**Creates:**
- 4 test users
- 12+ sample payouts
- Multiple currencies (USD, EUR, GBP)

---

### `test-api.sh`

Run API tests.

```bash
./scripts/test-api.sh
```

**Note:** Backend must be running first.

---

### `clean.sh`

Clean up Docker resources.

```bash
./scripts/clean.sh
```

**Warning:** Removes containers, volumes, and images.

---

## Typical Workflow

```bash
# 1. Start services
./scripts/start-dev.sh

# 2. Seed database (optional)
./scripts/seed-db.sh

# 3. Test API (optional)
./scripts/test-api.sh

# 4. View logs (optional)
./scripts/logs.sh

# 5. Stop services
./scripts/stop-dev.sh
```

---

## Tips

- Run all scripts from project root
- Hot reload enabled for frontend and backend
- Database data persists between restarts
- Use `--build` flag if dependencies change

---

## Troubleshooting

### Rebuild Containers

```bash
./scripts/stop-dev.sh
./scripts/start-dev.sh  # Auto-rebuilds
```

### View Specific Logs

```bash
docker logs tymepay-backend
docker logs tymepay-frontend
docker logs tymepay-db
```

### Database Access

```bash
docker exec -it tymepay-db psql -U postgres -d tymepay
```

### Run Backend Commands

```bash
docker exec -it tymepay-backend python seed.py
docker exec -it tymepay-backend pip list
```

---

[← Back to Documentation](README.md)
