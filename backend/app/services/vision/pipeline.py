"""Non-blocking multimodal vision pipeline orchestration."""

import asyncio
from dataclasses import asdict, dataclass
from collections.abc import Callable

import cv2
import numpy as np
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.session import SessionLocal
from app.services.face import face_service
from app.services.face.liveness import LivenessService
from app.services.vision.face_pipeline import FacePipeline
from app.services.vision.gesture import GestureRecognizer
from app.services.vision.object_detection import ObjectDetector, get_object_detector
from app.services.vision.scene import SceneUnderstandingService
from app.services.vision.tracker import ObjectTracker


@dataclass(frozen=True)
class VisionResult:
    """A serializable result for one processed video frame."""

    frame_id: str
    faces: list[dict]
    objects: list[dict]
    gestures: list[dict]
    scene: dict


class VisionPipeline:
    """Execute CPU-bound multimodal analysis off the WebSocket event loop."""

    def __init__(
        self,
        object_detector: ObjectDetector | None = None,
        gesture_recognizer: GestureRecognizer | None = None,
        tracker: ObjectTracker | None = None,
        face_pipeline: FacePipeline | None = None,
        session_factory: Callable[[], Session] = SessionLocal,
    ) -> None:
        self._object_detector = object_detector or get_object_detector()
        self._gesture_recognizer = gesture_recognizer or GestureRecognizer()
        self._tracker = tracker or ObjectTracker()
        self._face_pipeline = face_pipeline or FacePipeline(
            face_service, LivenessService()
        )
        self._scene = SceneUnderstandingService()
        self._session_factory = session_factory

    @staticmethod
    def preprocess(image: np.ndarray) -> np.ndarray:
        """Constrain dimensions while preserving aspect ratio and BGR format."""
        height, width = image.shape[:2]
        scale = min(1.0, settings.frame_width / width, settings.frame_height / height)
        if scale < 1:
            return cv2.resize(
                image,
                (int(width * scale), int(height * scale)),
                interpolation=cv2.INTER_AREA,
            )
        return image

    def _process(self, frame_id: str, image: np.ndarray) -> VisionResult:
        processed = self.preprocess(image)
        session = self._session_factory()
        try:
            faces = [
                asdict(face) for face in self._face_pipeline.process(processed, session)
            ]
        finally:
            session.close()
        detections = self._object_detector.detect(processed)
        objects = [
            {
                "id": track_id,
                "class": detection.label,
                "confidence": detection.confidence,
                "bbox": list(detection.bbox),
            }
            for track_id, detection in self._tracker.update(detections)
        ]
        gestures = [
            asdict(gesture) for gesture in self._gesture_recognizer.recognize(processed)
        ]
        return VisionResult(
            frame_id,
            faces,
            objects,
            gestures,
            asdict(self._scene.summarize(detections)),
        )

    async def process(self, frame_id: str, image: np.ndarray) -> VisionResult:
        """Run inference in a worker thread so the event loop remains responsive."""
        return await asyncio.to_thread(self._process, frame_id, image)
