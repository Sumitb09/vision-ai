"""Transactional face registration use case."""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from loguru import logger
from app.database.models.face_embedding import FaceEmbedding
from app.database.models.user import User
from app.services.auth.duplicate_checker import DuplicateChecker, DuplicateEmailError


class RegistrationService:
    """Create a user and its ArcFace vector in one transaction."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def register(self, *, name: str, email: str, embedding: list[float]) -> User:
        checker = DuplicateChecker(self._session)
        checker.ensure_email_available(email)
        checker.ensure_face_available(embedding)
        try:
            user = User(name=name, email=email)
            self._session.add(user)
            self._session.flush()
            self._session.add(FaceEmbedding(user_id=user.id, embedding=embedding))
            self._session.commit()
            self._session.refresh(user)
            logger.info("Registered face-auth user id={}", user.id)
            return user
        except IntegrityError as exc:
            self._session.rollback()
            logger.warning("Registration conflict for email={}", email)
            raise DuplicateEmailError("Email is already registered.") from exc
        except Exception:
            self._session.rollback()
            logger.exception("Face registration transaction rolled back")
            raise
