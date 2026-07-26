"""SlowAPI configuration with user-aware rate-limit keys."""

from fastapi import Request
from slowapi import Limiter

from app.services.auth.jwt import decode_access_token


def rate_limit_key(request: Request) -> str:
    """Use verified JWT subject when available, otherwise the client IP address."""
    authorization = request.headers.get("authorization", "")
    if authorization.lower().startswith("bearer "):
        try:
            return f"user:{decode_access_token(authorization[7:])}"
        except Exception:
            pass
    return f"ip:{request.client.host if request.client else 'unknown'}"


limiter = Limiter(key_func=rate_limit_key, default_limits=["120/minute"])
