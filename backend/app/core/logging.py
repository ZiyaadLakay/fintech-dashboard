import structlog
from typing import Any


def configure_logging() -> None:
    """Configure structured logging for the application"""
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging_level=20),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str) -> Any:
    """
    Get a logger instance
    
    Args:
        name: The name of the logger
        
    Returns:
        A structlog logger instance
    """
    return structlog.get_logger(name)

