"""Face login use case."""

from sqlalchemy.orm import Session
from loguru import logger
from app.core.config import settings
from app.database.models.user import User
from app.services.auth.vector_search import nearest_face


class AuthenticationError(ValueError):
    """Raised when face authentication fails."""


class LoginService:
    """Authenticate a normalized face embedding against pgvector."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def authenticate(self, embedding: list[float]) -> User:
        match = nearest_face(self._session, embedding)
        if match is None or match.similarity < settings.face_match_threshold:
            logger.info("Face authentication failed")
            raise AuthenticationError("Face authentication failed.")
        logger.info(
            "Face authentication succeeded for user id={}", match.embedding.user_id
        )
        return match.embedding.user
