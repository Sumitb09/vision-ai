"""Duplicate identity checks."""

from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database.models.user import User
from app.services.auth.vector_search import nearest_face


class DuplicateEmailError(ValueError):
    """Raised when an email is already enrolled."""


class DuplicateFaceError(ValueError):
    """Raised when a face is already enrolled."""


class DuplicateChecker:
    """Perform database-backed duplicate checks before registration."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def ensure_email_available(self, email: str) -> None:
        if self._session.scalar(select(User.id).where(User.email == email)) is not None:
            raise DuplicateEmailError("Email is already registered.")

    def ensure_face_available(self, embedding: list[float]) -> None:
        match = nearest_face(self._session, embedding)
        if match is not None and match.similarity >= settings.duplicate_face_threshold:
            raise DuplicateFaceError("This face is already registered.")
