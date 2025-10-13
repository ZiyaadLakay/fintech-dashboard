import logging
import structlog
from typing import Any, Optional
from contextvars import ContextVar


# Context variable for storing correlation ID across async contexts
correlation_context: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


def configure_logging() -> None:
    """
    Configure structured logging for the application with full observability support.
    
    Sets up structlog with:
    - ISO timestamp formatting
    - Log level information
    - Stack trace rendering
    - Exception info formatting
    - JSON output
    - Context variables for thread-safe correlation IDs
    """
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger() -> Any:
    """
    Get a logger instance with structured logging support.
    
    Returns:
        A structlog logger instance that supports correlation IDs via contextvars
    """
    return structlog.get_logger()


def get_current_correlation_id() -> Optional[str]:
    """
    Get the current correlation ID from context.
    
    This function retrieves the correlation ID that was set by the middleware
    for the current request context. It's used by tracing decorators and other
    utilities to maintain correlation across function calls.
    
    Returns:
        The current correlation ID if set, None otherwise
    """
    return correlation_context.get()


def set_correlation_id(correlation_id: str) -> None:
    """
    Set the correlation ID in the current context.
    
    This function should be called by middleware to establish the correlation ID
    for the current request. The ID will then be available to all functions
    executed within this context.
    
    Args:
        correlation_id: The correlation ID to set
    """
    correlation_context.set(correlation_id)

