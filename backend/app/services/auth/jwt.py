"""JWT creation, validation, and FastAPI current-user dependencies."""

from datetime import UTC, datetime, timedelta
from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.models.user import User
from app.database.session import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.api_prefix}/auth/login-face")
credentials_exception = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials.",
    headers={"WWW-Authenticate": "Bearer"},
)


def create_access_token(user_id: int) -> str:
    """Create a signed access token for a user."""
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.jwt_expire_minutes)
    return jwt.encode(
        {"sub": str(user_id), "exp": expires_at, "typ": "access"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def create_refresh_token(user_id: int) -> str:
    """Create a long-lived signed refresh token for an authenticated user."""
    expires_at = datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
    return jwt.encode(
        {"sub": str(user_id), "exp": expires_at, "typ": "refresh"},
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> int:
    """Verify a token and return its subject user id."""
    try:
        payload = _decode_with_rotation(token)
        if payload.get("typ", "access") != "access":
            raise credentials_exception
        subject = payload.get("sub")
        if subject is None:
            raise credentials_exception
        return int(subject)
    except (JWTError, ValueError) as exc:
        raise credentials_exception from exc


def decode_refresh_token(token: str) -> int:
    """Verify a refresh token and return its user id, accepting rotated signing keys."""
    try:
        payload = _decode_with_rotation(token)
        if payload.get("typ") != "refresh" or payload.get("sub") is None:
            raise credentials_exception
        return int(payload["sub"])
    except (JWTError, ValueError) as exc:
        raise credentials_exception from exc


def _decode_with_rotation(token: str) -> dict:
    """Try the active key first, then the previous configured key during rotation."""
    keys = [settings.secret_key]
    if settings.previous_jwt_secret_key:
        keys.append(settings.previous_jwt_secret_key)
    last_error: JWTError | None = None
    for key in keys:
        try:
            return jwt.decode(token, key, algorithms=[settings.jwt_algorithm])
        except JWTError as exc:
            last_error = exc
    raise last_error or JWTError("Invalid token")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[Session, Depends(get_db)],
) -> User:
    """Resolve the authenticated current user from a bearer token."""
    user = session.get(User, decode_access_token(token))
    if user is None:
        raise credentials_exception
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
