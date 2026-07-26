"""Lazy Ultralytics YOLO object detection."""

from functools import lru_cache
from typing import Any

import numpy as np
from loguru import logger

from app.core.config import settings
from app.services.vision.tracker import Detection


class ObjectDetector:
    """Run YOLO inference without loading model weights until first use."""

    def __init__(
        self, model_name: str | None = None, confidence: float | None = None
    ) -> None:
        self._model_name = model_name or settings.yolo_model
        self._confidence = (
            confidence if confidence is not None else settings.yolo_confidence
        )
        self._model: Any | None = None

    def _get_model(self) -> Any:
        if self._model is None:
            try:
                from ultralytics import YOLO
            except ImportError as exc:
                raise RuntimeError("Ultralytics is not installed.") from exc
            logger.info("Loading YOLO model {}", self._model_name)
            self._model = YOLO(self._model_name)
        return self._model

    def detect_batch(self, images: list[np.ndarray]) -> list[list[Detection]]:
        """Return detections for each BGR image in a batch."""
        if not images:
            return []
        results = self._get_model().predict(
            images, conf=self._confidence, verbose=False
        )
        detections: list[list[Detection]] = []
        for result in results:
            names = result.names
            frame: list[Detection] = []
            for box in result.boxes:
                coordinates = tuple(float(value) for value in box.xyxy[0].tolist())
                class_id = int(box.cls[0].item())
                frame.append(
                    Detection(
                        str(names[class_id]), float(box.conf[0].item()), coordinates
                    )
                )
            detections.append(frame)
        return detections

    def detect(self, image: np.ndarray) -> list[Detection]:
        """Return detector results for one frame."""
        return self.detect_batch([image])[0]


@lru_cache(maxsize=1)
def get_object_detector() -> ObjectDetector:
    """Return the process-wide YOLO detector."""
    return ObjectDetector()
