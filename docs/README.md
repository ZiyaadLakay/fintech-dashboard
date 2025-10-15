# TymePay Documentation

Complete documentation for the TymePay fintech platform.

---

## Getting Started

**New to TymePay?** Start here:

- **[Quick Start](QUICKSTART.md)** - Get running in 5 minutes
- **[Docker Guide](DOCKER.md)** - Docker setup and configuration
- **[Scripts Guide](SCRIPTS.md)** - Helper scripts for development

---

## Development

**Building features?** Read these:

- **[API Reference](API.md)** - Complete API endpoints and examples
- **[Backend Guide](BACKEND.md)** - Backend architecture and setup
- **[Database Models](MODELS.md)** - Schema and data models
- **[Seeding Guide](SEEDING.md)** - Populate test data

---

## Testing

**Testing the application?**

- **[Postman Collection](POSTMAN.md)** - Import and test with Postman
  - Collection: `../backend/TymePay-API.postman_collection.json`
  - Environment: `../backend/TymePay-API.postman_environment.json`

---

## Deployment

**Going to production?**

- **[Deployment Guide](DEPLOYMENT.md)** - Deploy to Vercel and Render

---

## Quick Reference

| Task | Documentation |
|------|---------------|
| Start the app | [Quick Start](QUICKSTART.md) |
| View API endpoints | [API Reference](API.md) |
| Setup database | [Backend Guide](BACKEND.md) |
| Add test data | [Seeding Guide](SEEDING.md) |
| Test with Postman | [Postman Guide](POSTMAN.md) |
| Deploy to production | [Deployment Guide](DEPLOYMENT.md) |
| Run helper scripts | [Scripts Guide](SCRIPTS.md) |
| Understand data models | [Database Models](MODELS.md) |

---

## Project Structure

```
fintech-dashboard/
├── backend/           # FastAPI backend
├── frontend/          # React frontend
├── scripts/           # Helper scripts
├── docs/              # Documentation (you are here)
└── README.md          # Main project README
```

---

## Need Help?

1. Check the relevant documentation above
2. Review API docs: http://localhost:8000/docs
3. View logs: `docker logs tymepay-backend`
4. Check [troubleshooting sections](QUICKSTART.md#troubleshooting)

---

[← Back to Main README](../README.md)
