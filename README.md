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

The easiest way to get started is using Docker:

```bash
# Start the development environment
./scripts/start-dev.sh

# The frontend will be available at http://localhost:3000
# Hot reloading is enabled - changes to source files will automatically refresh
```

**Available Scripts:**
- `./scripts/start-dev.sh` - Start the frontend dev server
- `./scripts/stop-dev.sh` - Stop the dev server
- `./scripts/logs.sh` - View real-time logs
- `./scripts/clean.sh` - Clean up Docker resources

See `scripts/README.md` for more details on available commands.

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
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
