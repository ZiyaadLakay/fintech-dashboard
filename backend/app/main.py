from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware
from app.core.config import get_settings
from app.db.init_db import init_db
from app.routes import auth, payouts, webhooks, mock_provider, logout

# Load environment variables from .env file
load_dotenv()

# Get settings
settings = get_settings()

app = FastAPI(
    title="TymePay API",
    description="TymePay backend service for managing payouts with OAuth & JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Session middleware for OAuth (must be before CORS)
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.JWT_SECRET
)

# CORS middleware for frontend integration
# Allow both production and development origins
allowed_origins = [settings.FRONTEND_URL]
if settings.ENVIRONMENT in ["local", "development"]:
    allowed_origins.extend(["http://localhost:5173", "http://localhost:3000"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,  # IMPORTANT: Required for cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(logout.router)
app.include_router(payouts.router)
app.include_router(webhooks.router)
app.include_router(mock_provider.router)


@app.on_event("startup")
async def startup_event():
    """Application startup event handler"""
    print("TymePay backend starting...")
    print(f"Environment: {settings.ENVIRONMENT}")
    
    # Initialize database
    init_db()


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        dict: Status of the service
    """
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT
    }

