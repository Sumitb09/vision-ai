"""Multi-face recognition and liveness pipeline."""

from dataclasses import dataclass

import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.auth.vector_search import nearest_face
from app.services.face.liveness import LivenessService
from app.services.face.service import FaceService


@dataclass(frozen=True)
class FaceObservation:
    """Face analysis result safe for WebSocket serialization."""

    bbox: tuple[float, float, float, float]
    name: str | None
    similarity: float
    authenticated: bool
    liveness_score: float


class FacePipeline:
    """Detect all faces and enrich each with liveness and identity metadata."""

    def __init__(
        self, face_service: FaceService, liveness_service: LivenessService
    ) -> None:
        self._face_service = face_service
        self._liveness_service = liveness_service

    def process(
        self, image: np.ndarray, session: Session | None = None
    ) -> list[FaceObservation]:
        """Analyze every detected face; identity lookup is optional without a DB session."""
        liveness = self._liveness_service.verify(image)
        observations: list[FaceObservation] = []
        for face in self._face_service.detect(image):
            embedding = self._face_service.get_face_embedding(face)
            match = nearest_face(session, embedding) if session is not None else None
            similarity = match.similarity if match else 0.0
            user = (
                match.embedding.user
                if match and similarity >= settings.face_match_threshold
                else None
            )
            box = tuple(float(value) for value in face.bbox.tolist())
            observations.append(
                FaceObservation(
                    box,
                    user.name if user else None,
                    similarity,
                    user is not None,
                    liveness.score,
                )
            )
        return observations
