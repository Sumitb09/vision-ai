"""Atlas Vision AI ASGI application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler
from app.api.v1.auth.router import router as auth_router
from app.api.v1.agent.router import router as agent_router
from app.api.v1.agents.router import router as agents_router
from app.api.v1.computer.router import router as computer_router
from app.api.v1.evaluation.router import router as evaluation_router
from app.api.v1.multimodal.router import router as multimodal_router
from app.api.v1.vision.router import router as vision_router
from app.core.config import settings
from app.core.middleware import SecurityHeadersMiddleware
from app.core.observability import configure_observability
from app.core.rate_limit import limiter
from app.api.health import router as health_router

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description="Atlas Vision AI production API",
    openapi_tags=[
        {"name": "Authentication", "description": "Face and JWT authentication."},
        {"name": "Vision", "description": "Real-time computer vision streaming."},
        {
            "name": "Multimodal Vision AI",
            "description": "Document, OCR, and VLM analysis.",
        },
        {"name": "Agent", "description": "Permissioned agent orchestration."},
        {
            "name": "Computer Use",
            "description": "Confirmation-gated desktop automation.",
        },
        {"name": "Operations", "description": "Health and observability endpoints."},
    ],
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
if settings.environment == "production":
    app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.allowed_origins.split(",")],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token"],
)
configure_observability(app)
app.include_router(health_router)
app.include_router(auth_router, prefix=settings.api_prefix)
app.include_router(agent_router, prefix=settings.api_prefix)
app.include_router(agents_router, prefix=settings.api_prefix)
app.include_router(computer_router, prefix=settings.api_prefix)
app.include_router(evaluation_router, prefix=settings.api_prefix)
app.include_router(multimodal_router, prefix=settings.api_prefix)
app.include_router(vision_router, prefix=settings.api_prefix)
