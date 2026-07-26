"""Singleton InsightFace detector."""

from functools import lru_cache
from typing import Any
import numpy as np
from loguru import logger


class FaceDetector:
    """Detect faces with a lazily loaded InsightFace model."""

    def __init__(self) -> None:
        self._model: Any | None = None

    def _get_model(self) -> Any:
        if self._model is None:
            try:
                from insightface.app import FaceAnalysis
            except ImportError as exc:
                raise RuntimeError("InsightFace is not installed.") from exc
            logger.info("Loading InsightFace FaceAnalysis model")
            self._model = FaceAnalysis(
                name="buffalo_l", providers=["CPUExecutionProvider"]
            )
            self._model.prepare(ctx_id=0, det_size=(640, 640))
        return self._model

    def detect(self, image: np.ndarray) -> list[Any]:
        """Return all faces detected in an OpenCV BGR image."""
        return list(self._get_model().get(image))


@lru_cache(maxsize=1)
def get_face_detector() -> FaceDetector:
    """Return the application-wide detector."""
    return FaceDetector()
