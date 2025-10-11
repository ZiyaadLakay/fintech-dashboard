from fastapi import FastAPI
from dotenv import load_dotenv
from app.core.config import get_settings
from app.db.init_db import init_db
from app.routes import payouts, webhooks, mock_provider

# Load environment variables from .env file
load_dotenv()

# Get settings
settings = get_settings()

app = FastAPI(
    title="TymePay API",
    description="TymePay backend service for managing payouts",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Include routers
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

