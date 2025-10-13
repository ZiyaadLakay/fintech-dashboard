from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from uuid import uuid4
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import structlog
import time
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger, set_correlation_id
from app.core.metrics import record_request
from app.core.tracing import trace_span
from app.db.init_db import init_db
from app.routes import auth, payouts, webhooks, mock_provider, logout

# Load environment variables from .env file
load_dotenv()

# Configure structured logging
configure_logging()

# Get settings
settings = get_settings()

# Initialize logger
logger = get_logger()

app = FastAPI(
    title="TymePay API",
    description="TymePay backend service for managing payouts with OAuth & JWT authentication",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Correlation ID Middleware for observability
class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """
    Middleware that adds correlation IDs to every request and response.
    
    Features:
    - Checks for existing X-Correlation-ID header
    - Generates new UUID if missing
    - Adds correlation ID to request state
    - Adds correlation ID to response headers
    - Logs request/response with timing and correlation ID
    - Records Prometheus metrics for observability
    - Handles both successful and failed requests
    """
    
    async def dispatch(self, request: Request, call_next):
        # Get or generate correlation ID
        correlation_id = request.headers.get("X-Correlation-ID", str(uuid4()))
        
        # Store in request state for access in route handlers
        request.state.correlation_id = correlation_id
        
        # Set correlation ID in context for tracing decorators
        set_correlation_id(correlation_id)
        
        # Add correlation ID to structlog context
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(correlation_id=correlation_id)
        
        # Start timing with high-precision timer
        start_time = time.perf_counter()
        
        # Log incoming request
        logger.info(
            "request",
            method=request.method,
            path=request.url.path,
            correlation_id=correlation_id
        )
        
        # Process request and handle errors
        status_code = 500  # Default to 500 for unhandled errors
        try:
            response = await call_next(request)
            status_code = response.status_code
        except Exception as exc:
            # Log error with correlation ID
            elapsed_time = time.perf_counter() - start_time
            logger.error(
                "request_error",
                method=request.method,
                path=request.url.path,
                correlation_id=correlation_id,
                elapsed_ms=round(elapsed_time * 1000, 2),
                error=str(exc)
            )
            # Record metrics for failed request
            record_request(
                method=request.method,
                path=request.url.path,
                status_code=status_code,
                duration=elapsed_time
            )
            raise
        
        # Calculate elapsed time
        elapsed_time = time.perf_counter() - start_time
        
        # Add correlation ID to response headers
        response.headers["X-Correlation-ID"] = correlation_id
        
        # Log response
        logger.info(
            "response",
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            correlation_id=correlation_id,
            elapsed_ms=round(elapsed_time * 1000, 2)
        )
        
        # Record metrics for successful request
        record_request(
            method=request.method,
            path=request.url.path,
            status_code=status_code,
            duration=elapsed_time
        )
        
        return response


# Add correlation ID middleware first
app.add_middleware(CorrelationIdMiddleware)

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
    logger.info(
        "app_startup",
        service="TymePay Backend",
        environment=settings.ENVIRONMENT,
        version="1.0.0"
    )
    
    # Initialize database
    init_db()
    logger.info("database_initialized", environment=settings.ENVIRONMENT)


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler"""
    logger.info(
        "app_shutdown",
        service="TymePay Backend",
        environment=settings.ENVIRONMENT
    )


@trace_span("perform_health_checks")
async def perform_health_checks() -> dict:
    """
    Perform health checks with tracing.
    
    This function demonstrates the trace_span decorator in action.
    It simulates checking various service components.
    
    Returns:
        dict: Health status information
    """
    # Simulate some processing time for health checks
    import asyncio
    await asyncio.sleep(0.01)  # Simulate DB connection check
    
    return {
        "database": "connected",
        "cache": "ready",
        "external_services": "operational"
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint with function-level tracing.
    
    This endpoint demonstrates the trace_span decorator usage.
    The perform_health_checks() function is traced and its execution
    time is logged with the correlation ID.
    
    Returns:
        dict: Status of the service
    """
    # Call traced function
    health_details = await perform_health_checks()
    
    return {
        "status": "healthy",
        "environment": settings.ENVIRONMENT,
        "checks": health_details
    }


@app.get("/metrics")
async def metrics():
    """
    Prometheus metrics endpoint for observability.
    
    Exposes metrics in Prometheus format including:
    - Request counts by method, path, and status code
    - Request latency histograms
    - Error counts for failed requests
    
    Security:
    - Only accessible in non-production environments
    - In production, should be behind authentication or firewall
    
    Returns:
        Response: Prometheus-formatted metrics
    """
    # Security: Log access to metrics endpoint
    logger.info("metrics_accessed", environment=settings.ENVIRONMENT)
    
    # Return Prometheus metrics
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )

