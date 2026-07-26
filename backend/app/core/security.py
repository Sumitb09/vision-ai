"""Backward-compatible exports for JWT helpers."""

from app.services.auth.jwt import create_access_token

__all__ = ["create_access_token"]
