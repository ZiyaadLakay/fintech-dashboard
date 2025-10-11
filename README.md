# 💸 TymePay — Fintech Payout Platform

TymePay is a modern full-stack fintech application that allows users to log in securely using OAuth (Google or GitHub), create payout requests, and track their payout statuses in real time.  
It simulates integration with a third-party payments provider to demonstrate a reliable, observable, and secure end-to-end payout workflow.

---

## 🚀 Features

- **OAuth2 Login** with Google or GitHub (secure PKCE flow)
- **Authenticated Dashboard**
  - View user profile info
  - Create new payouts (amount + currency)
  - Paginated list of payouts with live status updates
- **Mock Payments Integration**
  - Simulates third-party payment processing
  - Handles webhooks for payout status updates
  - Includes retry logic, rate-limiting, and idempotency
- **Observability**
  - Structured JSON logging with correlation IDs
  - Basic metrics and clear error handling
- **Security**
  - Input validation and sanitization via Pydantic
  - Verified webhook signatures (HMAC)
  - No secrets or PII logged
  - Rate-limited payout creation

---

## 🧠 Architecture Overview

Frontend (React + Vite + TypeScript)
↓
Backend (FastAPI + Python)
↓
PostgreSQL (via Supabase/Neon)
↓
Mock Payment Provider (internal FastAPI route)


### Data Flow
1. User logs in via OAuth and is stored in the database.
2. User submits a payout → `/payouts`  
   - Stored in DB with status `"pending"`.
   - Backend calls mock payment provider.
3. Mock provider simulates processing and sends a webhook → `/webhooks/payments`.
4. Backend verifies signature, updates DB status.
5. User sees real-time status updates on the dashboard.

---

## 🧩 Tech Stack

| Layer | Technology | Notes |
|-------|-------------|-------|
| Frontend | React + TypeScript + Vite | OAuth UI, dashboard, and payout management |
| Backend | FastAPI (Python) | API layer, business logic, mock provider |
| Database | PostgreSQL | Persistent user and payout storage |
| ORM | SQLModel / SQLAlchemy | Typed models and queries |
| Auth | OAuth2 (Google / GitHub) | Secure authentication |
| Logging | structlog + correlation middleware | Structured, traceable logs |
| Containerization | Docker + Docker Compose | Development environment with hot reloading |
| Deployment | Render / Fly.io / Vercel | Cloud deployment ready |

---

## 📦 API Endpoints (Backend)

| Method | Endpoint | Description |
|--------|-----------|-------------|
| `POST` | `/payouts` | Create a new payout (idempotent) |
| `GET` | `/payouts?page=N` | List payouts (paginated) |
| `POST` | `/webhooks/payments` | Receive payment status updates |
| `POST` | `/mock/payments` | Simulated third-party API (internal) |

---

## 🗄️ Database Models

### `User`
- `id`: UUID  
- `oauth_provider`: str  
- `oauth_user_id`: str  
- `name`: str  
- `email`: str (optional)  
- `created_at`: datetime  

### `Payout`
- `id`: UUID  
- `user_id`: FK → User  
- `amount`: Decimal  
- `currency`: str  
- `status`: Enum(`pending`, `processing`, `completed`, `failed`)  
- `provider_txn_id`: str (nullable)  
- `created_at`: datetime  
- `updated_at`: datetime  

---

## 🧰 Local Development

### Prerequisites
- Docker & Docker Compose (recommended for easy setup)
- **OR** Python 3.11+ and Node.js 18+ (for local development without Docker)
- PostgreSQL (local or hosted)

### Docker Setup (Recommended)

The easiest way to get started is using Docker. This will start the entire stack:
- PostgreSQL database on port 5432
- Backend API on http://localhost:8000
- Frontend on http://localhost:3000

```bash
# Start the development environment (all services)
./scripts/start-dev.sh

# The services will be available at:
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
# - Database: localhost:5432
```

Hot reloading is enabled for both frontend and backend - changes to source files will automatically refresh.

**Available Scripts:**
- `./scripts/start-dev.sh` - Start all services (frontend + backend + database)
- `./scripts/stop-dev.sh` - Stop all services
- `./scripts/logs.sh` - View real-time logs
- `./scripts/clean.sh` - Clean up Docker resources

See [docs/SCRIPTS.md](docs/SCRIPTS.md) for more details on available commands.

### Manual Setup (Without Docker)

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
# Available at http://localhost:3000
```

#### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your database URL
uvicorn app.main:app --reload
# Available at http://localhost:8000
```

---

## 📚 Documentation

Complete documentation is available in the [`docs/`](docs/) folder:

### Getting Started
- **[Quick Start Guide](docs/QUICKSTART.md)** - Get TymePay running in under 5 minutes
- **[Docker Setup](docs/DOCKER.md)** - Detailed Docker configuration and usage
- **[Scripts Guide](docs/SCRIPTS.md)** - Helper scripts for development
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Deploy to production (Vercel + Render)

### Backend Documentation
- **[API Reference](docs/API.md)** - Complete API endpoints and examples
- **[Backend Guide](docs/BACKEND.md)** - Backend setup and development
- **[Database Models](docs/MODELS.md)** - Database schema and relationships
- **[Seeding Guide](docs/SEEDING.md)** - Database seeding for development

### Testing
- **[Postman Collection](docs/POSTMAN.md)** - API testing with Postman
  - Import `backend/TymePay-API.postman_collection.json`
  - Import `backend/TymePay-API.postman_environment.json`

### Other
- **[Attributions](docs/ATTRIBUTIONS.md)** - Third-party resources and licenses

---

## 🧪 Testing

### Quick API Test

```bash
# Make sure the backend is running
./scripts/start-dev.sh

# In another terminal, test the API
curl http://localhost:8000/health

# Run the full test suite
cd backend
python test_api.py
```

### Using Postman

1. Import the Postman collection from `backend/TymePay-API.postman_collection.json`
2. Import the environment from `backend/TymePay-API.postman_environment.json`
3. Run "Get Auth Token" to authenticate
4. Test all endpoints!

See [docs/POSTMAN.md](docs/POSTMAN.md) for detailed instructions.

---

## 🚢 Deployment

Deploy to production in 30 minutes:
- **Frontend**: Vercel
- **Backend**: Render
- **Database**: Render PostgreSQL
- **Cost**: Free tier available ($0/month) or $34/month for production

📖 **[Deployment Guide](docs/DEPLOYMENT.md)** - Complete step-by-step instructions

### What's Configured

- `backend/render.yaml` - Render blueprint for auto-setup
- `frontend/vercel.json` - Vercel configuration
- `backend/env.production.example` - Environment variables template
- `.github/workflows/deploy.yml` - CI/CD pipeline
- Production-ready CORS & security settings

### Quick Setup

1. **OAuth**: Create Google/GitHub OAuth apps
2. **Render**: Deploy backend + PostgreSQL
3. **Vercel**: Deploy frontend
4. **Configure**: Update environment variables
5. **Done**: Auto-deploys on every git push

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full instructions.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📄 License

This project is open source and available under the MIT License.

---

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- UI components from [shadcn/ui](https://ui.shadcn.com/)
- Photos from [Unsplash](https://unsplash.com)
