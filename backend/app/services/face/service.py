"""High-level face detection and embedding service."""

from typing import Any
import numpy as np
from app.services.face.detector import FaceDetector, get_face_detector
from app.services.face.embedder import FaceEmbedder


class FaceValidationError(ValueError):
    """Raised when an image does not contain exactly one face."""


class NoFaceDetectedError(FaceValidationError):
    """Raised when no face is detected."""


class MultipleFacesDetectedError(FaceValidationError):
    """Raised when more than one face is detected."""


class FaceService:
    """Enforce single-face input and generate ArcFace embeddings."""

    def __init__(
        self, detector: FaceDetector | None = None, embedder: FaceEmbedder | None = None
    ) -> None:
        self._detector, self._embedder = detector, embedder or FaceEmbedder()

    @property
    def detector(self) -> FaceDetector:
        return self._detector or get_face_detector()

    def detect(self, image: np.ndarray) -> list[Any]:
        return self.detector.detect(image)

    def get_single_face(self, image: np.ndarray) -> Any:
        faces = self.detect(image)
        if not faces:
            raise NoFaceDetectedError(
                "No face detected. Provide an image with exactly one face."
            )
        if len(faces) > 1:
            raise MultipleFacesDetectedError(
                "Multiple faces detected. Provide an image with exactly one face."
            )
        return faces[0]

    def get_embedding(self, image: np.ndarray) -> list[float]:
        return self._embedder.extract(self.get_single_face(image))

    def get_face_embedding(self, face: Any) -> list[float]:
        """Extract a validated ArcFace embedding from a previously detected face."""
        return self._embedder.extract(face)
