"""Thin face-authentication HTTP endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.face import (
    FaceLoginRequest,
    LoginResponse,
    FaceRegistrationRequest,
    RegistrationResponse,
    UserResponse,
)
from app.services.auth.duplicate_checker import DuplicateEmailError, DuplicateFaceError
from app.services.auth.login import AuthenticationError
from app.services.auth.service import AuthService, LivenessFailedError
from app.services.face.service import FaceValidationError
from app.utils.image import InvalidImageError

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _bad_request(exc: ValueError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post(
    "/register-face",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_face(
    request: FaceRegistrationRequest, session: Session = Depends(get_db)
) -> RegistrationResponse:
    """Register a new user after face and liveness validation."""
    try:
        user = AuthService(session).register_face(request)
    except (InvalidImageError, FaceValidationError, LivenessFailedError) as exc:
        raise _bad_request(exc) from exc
    except (DuplicateEmailError, DuplicateFaceError) as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    return RegistrationResponse(
        user_id=user.id, message="Face registered successfully."
    )


@router.post("/login-face", response_model=LoginResponse)
def login_face(
    request: FaceLoginRequest, session: Session = Depends(get_db)
) -> LoginResponse:
    """Authenticate a live single face and issue an access token."""
    try:
        result = AuthService(session).login_face(request)
    except (InvalidImageError, FaceValidationError, LivenessFailedError) as exc:
        raise _bad_request(exc) from exc
    except AuthenticationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc
    return LoginResponse(
        access_token=result.access_token,
        user=UserResponse(id=result.user_id, name=result.name, email=result.email),
    )
