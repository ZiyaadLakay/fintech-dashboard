"""
Prometheus metrics for observability and monitoring.

This module provides lightweight performance and error metrics to monitor:
- Request volume by endpoint
- Response latency distribution
- Error rates and counts

Metrics are exposed in Prometheus format at /metrics endpoint.
"""

from prometheus_client import Counter, Histogram


# Request counter labeled by HTTP method, path, and status code
REQUEST_COUNT = Counter(
    "request_count_total",
    "Total number of HTTP requests",
    ["method", "path", "status_code"]
)

# Request latency histogram for performance monitoring
REQUEST_LATENCY = Histogram(
    "request_latency_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0)
)

# Error counter for failed requests (status_code >= 400)
REQUEST_ERRORS = Counter(
    "request_errors_total",
    "Total number of failed HTTP requests",
    ["method", "path", "status_code"]
)


def record_request(method: str, path: str, status_code: int, duration: float) -> None:
    """
    Record request metrics for observability.
    
    This function updates Prometheus metrics with request details:
    - Increments request counter
    - Records latency in histogram
    - Increments error counter if status_code >= 400
    
    Args:
        method: HTTP method (GET, POST, etc.)
        path: Request path (e.g., /health, /payouts)
        status_code: HTTP response status code
        duration: Request duration in seconds
        
    Security notes:
    - Uses low-cardinality labels (no dynamic IDs or tokens)
    - Never includes secrets or PII in labels
    - Path normalization should be done by caller if needed
    """
    # Record request count
    REQUEST_COUNT.labels(
        method=method,
        path=path,
        status_code=str(status_code)
    ).inc()
    
    # Record request latency
    REQUEST_LATENCY.labels(
        method=method,
        path=path
    ).observe(duration)
    
    # Record error if status code indicates failure
    if status_code >= 400:
        REQUEST_ERRORS.labels(
            method=method,
            path=path,
            status_code=str(status_code)
        ).inc()

