"""MediaPipe FaceMesh blink detection using eye aspect ratio."""

import math
from dataclasses import dataclass
import cv2
import numpy as np
from loguru import logger


@dataclass
class BlinkState:
    eyes_closed: bool = False
    blink_count: int = 0


class BlinkDetector:
    """Detect blink transitions using averaged left/right eye aspect ratio."""

    _LEFT, _RIGHT = (33, 160, 158, 133, 153, 144), (362, 385, 387, 263, 373, 380)

    def __init__(self, ear_threshold: float = 0.20) -> None:
        self.ear_threshold, self.state, self._mesh = ear_threshold, BlinkState(), None

    def _get_mesh(self):
        if self._mesh is None:
            try:
                import mediapipe as mp
            except ImportError as exc:
                raise RuntimeError("MediaPipe is not installed.") from exc
            self._mesh = mp.solutions.face_mesh.FaceMesh(
                static_image_mode=False, max_num_faces=1, refine_landmarks=True
            )
        return self._mesh

    @staticmethod
    def _distance(a, b) -> float:
        return math.hypot(a.x - b.x, a.y - b.y)

    def eye_aspect_ratio(self, landmarks, indices: tuple[int, ...]) -> float:
        p1, p2, p3, p4, p5, p6 = (landmarks[index] for index in indices)
        horizontal = 2 * self._distance(p1, p4)
        return (
            0.0
            if horizontal == 0
            else (self._distance(p2, p6) + self._distance(p3, p5)) / horizontal
        )

    def process(self, frame: np.ndarray) -> tuple[bool, float]:
        result = self._get_mesh().process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if not result.multi_face_landmarks:
            return False, 0.0
        landmarks = result.multi_face_landmarks[0].landmark
        ear = (
            self.eye_aspect_ratio(landmarks, self._LEFT)
            + self.eye_aspect_ratio(landmarks, self._RIGHT)
        ) / 2
        closed, blink = (
            ear < self.ear_threshold,
            self.state.eyes_closed and ear >= self.ear_threshold,
        )
        if blink:
            self.state.blink_count += 1
            logger.debug("Blink detected; total={}", self.state.blink_count)
        self.state.eyes_closed = closed
        return blink, ear
