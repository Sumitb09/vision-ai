"""Metrics, tracing, and structured request observability setup."""

import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from loguru import logger
from prometheus_client import Counter, Histogram, make_asgi_app

REQUEST_COUNT = Counter(
    "atlas_http_requests_total", "HTTP requests", ["method", "path", "status"]
)
REQUEST_LATENCY = Histogram(
    "atlas_http_request_duration_seconds", "HTTP request latency", ["method", "path"]
)


async def metrics_middleware(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Emit request latency/count metrics and structured completion logs."""
    started = time.perf_counter()
    response = await call_next(request)
    path = request.url.path
    duration = time.perf_counter() - started
    REQUEST_COUNT.labels(request.method, path, response.status_code).inc()
    REQUEST_LATENCY.labels(request.method, path).observe(duration)
    logger.bind(
        method=request.method, path=path, status=response.status_code, duration=duration
    ).info("request_complete")
    return response


def configure_observability(app: FastAPI) -> None:
    """Attach Prometheus metrics and optionally enable OpenTelemetry instrumentation."""
#    app.middleware("http")(metrics_middleware)
    app.mount("/metrics", make_asgi_app())
#    try:
#        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

#        FastAPIInstrumentor.instrument_app(app)
#    except ImportError:
#        logger.warning("OpenTelemetry FastAPI instrumentation is not installed.")
