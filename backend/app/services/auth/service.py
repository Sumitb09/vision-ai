"""Application orchestration for face registration and login."""

from dataclasses import dataclass
from sqlalchemy.orm import Session
from app.schemas.face import FaceLoginRequest, FaceRegistrationRequest
from app.services.auth.jwt import create_access_token
from app.services.auth.login import LoginService
from app.services.auth.registration import RegistrationService
from app.services.face.liveness import LivenessService
from app.services.face.service import FaceService
from app.utils.image import base64_to_image


class LivenessFailedError(ValueError):
    """Raised when passive liveness does not meet the configured threshold."""


@dataclass(frozen=True)
class LoginResult:
    user_id: int
    name: str
    email: str
    access_token: str


class AuthService:
    """Coordinate input decoding, liveness, face processing, and persistence use cases."""

    def __init__(
        self,
        session: Session,
        face_service: FaceService | None = None,
        liveness_service: LivenessService | None = None,
    ) -> None:
        self._session, self._face_service = session, face_service or FaceService()
        self._liveness_service = liveness_service or LivenessService()

    def register_face(self, request: FaceRegistrationRequest):
        image = base64_to_image(request.image)
        if not self._liveness_service.verify(image).passed:
            raise LivenessFailedError("Liveness verification failed.")
        return RegistrationService(self._session).register(
            name=request.name,
            email=str(request.email),
            embedding=self._face_service.get_embedding(image),
        )

    def login_face(self, request: FaceLoginRequest) -> LoginResult:
        image = base64_to_image(request.image)
        if not self._liveness_service.verify(image).passed:
            raise LivenessFailedError("Liveness verification failed.")
        user = LoginService(self._session).authenticate(
            self._face_service.get_embedding(image)
        )
        return LoginResult(user.id, user.name, user.email, create_access_token(user.id))
