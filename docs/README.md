# TymePay Documentation

Welcome to the TymePay documentation! This folder contains comprehensive guides and references for the entire project.

## 📖 Table of Contents

### 🚀 Getting Started

Start here if you're new to TymePay:

- **[Quick Start Guide](QUICKSTART.md)** - Get up and running in under 5 minutes
- **[Docker Setup](DOCKER.md)** - Complete Docker configuration and usage
- **[Scripts Guide](SCRIPTS.md)** - Helper scripts for development workflow
- **[Deployment Guide](DEPLOYMENT.md)** - Production deployment to Vercel & Render

### 🔧 Backend Documentation

Everything you need to know about the backend:

- **[API Reference](API.md)** - Complete API documentation with endpoints and examples
- **[Backend Guide](BACKEND.md)** - Backend setup, configuration, and development
- **[Database Models](MODELS.md)** - Database schema, models, and relationships
- **[Seeding Guide](SEEDING.md)** - Populate the database with test data

### 🧪 Testing

Tools and guides for testing:

- **[Postman Collection](POSTMAN.md)** - API testing with Postman
  - Collection file: `../backend/TymePay-API.postman_collection.json`
  - Environment file: `../backend/TymePay-API.postman_environment.json`

### 📝 Other

- **[Attributions](ATTRIBUTIONS.md)** - Third-party resources and licenses

---

## Quick Links

### Most Common Tasks

| Task | Documentation |
|------|---------------|
| Start the application | [Quick Start](QUICKSTART.md#start-everything) |
| View API endpoints | [API Reference](API.md#api-endpoints) |
| Deploy to production | [Deployment Guide](DEPLOYMENT.md) |
| Test with Postman | [Postman Guide](POSTMAN.md#quick-start) |
| Seed test data | [Seeding Guide](SEEDING.md#quick-start) |
| Run in Docker | [Docker Setup](DOCKER.md#usage) |
| Understand database schema | [Database Models](MODELS.md#models) |
| Use helper scripts | [Scripts Guide](SCRIPTS.md#available-scripts) |

---

## 🗂️ Project Structure

```
fintech-dashboard/
├── backend/           # FastAPI backend application
├── frontend/          # React + Vite frontend
├── scripts/           # Helper scripts for development
├── docs/              # Documentation (you are here!)
│   ├── API.md
│   ├── BACKEND.md
│   ├── DEPLOYMENT.md
│   ├── DOCKER.md
│   ├── MODELS.md
│   ├── POSTMAN.md
│   ├── QUICKSTART.md
│   ├── SCRIPTS.md
│   ├── SEEDING.md
│   └── ATTRIBUTIONS.md
└── README.md          # Main project README
```

---

## 📚 Learning Path

### For New Developers

1. Start with the [Quick Start Guide](QUICKSTART.md) to get everything running
2. Read the [API Reference](API.md) to understand the endpoints
3. Try the [Postman Collection](POSTMAN.md) to test the API
4. Review [Database Models](MODELS.md) to understand the data structure
5. Use the [Seeding Guide](SEEDING.md) to populate test data

### For Backend Developers

1. Read the [Backend Guide](BACKEND.md) for setup and architecture
2. Study [Database Models](MODELS.md) for schema details
3. Review [API Reference](API.md) for endpoint implementation
4. Use [Seeding Guide](SEEDING.md) for development data

### For Frontend Developers

1. Start with [Quick Start](QUICKSTART.md) to run the backend
2. Review [API Reference](API.md) to understand available endpoints
3. Use [Postman Collection](POSTMAN.md) to test API integration

### For DevOps/Infrastructure

1. Start with [Deployment Guide](DEPLOYMENT.md) for production deployment
2. Review [Docker Setup](DOCKER.md) for containerization
3. Check [Scripts Guide](SCRIPTS.md) for automation
4. Read [Backend Guide](BACKEND.md#environment-variables) for configuration

---

## 🔗 External Resources

- **Live API Docs**: http://localhost:8000/docs (when running)
- **Alternative Docs**: http://localhost:8000/redoc (when running)
- **Main Repository**: [README.md](../README.md)

---

## 💡 Tips

- All documentation files use relative links to reference each other
- Code examples are provided in most guides
- Troubleshooting sections are included where relevant
- Environment-specific instructions (Docker vs local) are clearly marked

---

## 📮 Need Help?

1. Check the relevant documentation section above
2. Review the troubleshooting sections in each guide
3. Check the API docs at http://localhost:8000/docs
4. Review logs with `docker logs tymepay-backend` or `docker logs tymepay-frontend`

---

[← Back to Main README](../README.md)

