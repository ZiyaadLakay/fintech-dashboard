"""
Function-level tracing decorators for observability.

This module provides decorators to measure and log execution time of functions
(e.g., API handlers, DB operations, external API calls) with automatic 
correlation ID propagation.
"""

import time
import functools
import inspect
from typing import Optional, Callable, Any
from app.core.logging import get_logger, get_current_correlation_id


logger = get_logger()


def trace_span(span_name: Optional[str] = None) -> Callable:
    """
    Decorator that traces function execution time and logs with correlation ID.
    
    Automatically detects and works with both synchronous and asynchronous functions.
    Captures start and end timestamps, computes duration, and logs structured output.
    
    Args:
        span_name: Optional name for the span. Defaults to function name.
        
    Returns:
        Decorated function that logs execution time with correlation ID
        
    Usage:
        @trace_span()
        def some_function():
            # function body
            
        @trace_span("custom_span_name")
        async def async_function():
            # async function body
            
    Example log output:
        {
            "timestamp": "2025-10-10T20:12:45Z",
            "level": "info",
            "event": "trace_span",
            "span": "create_payout",
            "duration_ms": 134.72,
            "correlation_id": "b3a0d9ef-7421-4b99-a3db-46b2f48b1ed7"
        }
    """
    def decorator(func: Callable) -> Callable:
        # Determine the span name
        span = span_name or func.__name__
        
        # Check if function is async
        if inspect.iscoroutinefunction(func):
            @functools.wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                # Start timing
                start_time = time.perf_counter()
                
                try:
                    # Execute the function
                    result = await func(*args, **kwargs)
                    return result
                finally:
                    # Calculate duration
                    end_time = time.perf_counter()
                    duration_ms = round((end_time - start_time) * 1000, 2)
                    
                    # Get current correlation ID from context
                    correlation_id = get_current_correlation_id()
                    
                    # Log the trace span
                    logger.info(
                        "trace_span",
                        span=span,
                        duration_ms=duration_ms,
                        correlation_id=correlation_id
                    )
            
            return async_wrapper
        else:
            @functools.wraps(func)
            def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
                # Start timing
                start_time = time.perf_counter()
                
                try:
                    # Execute the function
                    result = func(*args, **kwargs)
                    return result
                finally:
                    # Calculate duration
                    end_time = time.perf_counter()
                    duration_ms = round((end_time - start_time) * 1000, 2)
                    
                    # Get current correlation ID from context
                    correlation_id = get_current_correlation_id()
                    
                    # Log the trace span
                    logger.info(
                        "trace_span",
                        span=span,
                        duration_ms=duration_ms,
                        correlation_id=correlation_id
                    )
            
            return sync_wrapper
    
    return decorator

