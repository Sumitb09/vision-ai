"""Unit tests for authentication use cases and their boundaries."""

from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import pytest

from app.services.auth.duplicate_checker import DuplicateEmailError
from app.services.auth.jwt import create_access_token, decode_access_token
from app.services.auth.login import AuthenticationError, LoginService
from app.services.auth.registration import RegistrationService
from app.services.auth.vector_search import VectorMatch
from app.services.face.liveness import LivenessService
from app.services.face.service import (
    FaceService,
    MultipleFacesDetectedError,
    NoFaceDetectedError,
)


def test_registration_creates_user_and_embedding() -> None:
    session = Mock()
    session.scalar.return_value = None
    session.execute.return_value.first.return_value = None

    def assign_id(user):
        user.id = 7

    session.flush.side_effect = lambda: assign_id(session.add.call_args_list[0].args[0])
    user = RegistrationService(session).register(
        name="Ada", email="ada@example.com", embedding=[0.1] * 512
    )
    assert user.id == 7
    session.commit.assert_called_once()


def test_registration_rejects_duplicate_email() -> None:
    session = Mock()
    session.scalar.return_value = 1
    with pytest.raises(DuplicateEmailError):
        RegistrationService(session).register(
            name="Ada", email="ada@example.com", embedding=[0.1] * 512
        )
    session.commit.assert_not_called()


def test_login_uses_vector_similarity_threshold() -> None:
    session = Mock()
    user = SimpleNamespace(id=2)
    match = VectorMatch(
        embedding=SimpleNamespace(user=user, user_id=2), similarity=0.99
    )
    with patch("app.services.auth.login.nearest_face", return_value=match):
        assert LoginService(session).authenticate([0.1] * 512) is user
    with patch(
        "app.services.auth.login.nearest_face", return_value=None
    ), pytest.raises(AuthenticationError):
        LoginService(session).authenticate([0.1] * 512)


def test_jwt_round_trip() -> None:
    assert decode_access_token(create_access_token(42)) == 42


def test_vector_search_returns_similarity() -> None:
    session = Mock()
    record = SimpleNamespace(user_id=1)
    session.execute.return_value.first.return_value = (record, 0.08)
    from app.services.auth.vector_search import nearest_face

    assert nearest_face(session, [0.1] * 512).similarity == pytest.approx(0.92)


def test_liveness_service_rejects_blank_and_accepts_quality_image() -> None:
    service = LivenessService(threshold=0.1)
    assert not service.verify(np.zeros((32, 32, 3), dtype=np.uint8)).passed
    image = np.random.default_rng(1).integers(0, 255, (64, 64, 3), dtype=np.uint8)
    assert service.verify(image).passed


def test_face_service_requires_exactly_one_face() -> None:
    detector = Mock()
    service = FaceService(detector=detector)
    detector.detect.return_value = []
    with pytest.raises(NoFaceDetectedError):
        service.get_single_face(np.zeros((1, 1, 3), dtype=np.uint8))
    detector.detect.return_value = [Mock(), Mock()]
    with pytest.raises(MultipleFacesDetectedError):
        service.get_single_face(np.zeros((1, 1, 3), dtype=np.uint8))
