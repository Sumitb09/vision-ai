"""MediaPipe Hands gesture recognition."""

from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np


@dataclass(frozen=True)
class Gesture:
    """Recognized hand gesture."""

    name: str
    confidence: float


class GestureRecognizer:
    """Recognize common landmark-based hand gestures."""

    def __init__(self) -> None:
        self._hands: Any | None = None

    def _get_hands(self) -> Any:
        if self._hands is None:
            try:
                import mediapipe as mp
            except ImportError as exc:
                raise RuntimeError("MediaPipe is not installed.") from exc
            self._hands = mp.solutions.hands.Hands(
                static_image_mode=False, max_num_hands=4, min_detection_confidence=0.5
            )
        return self._hands

    @staticmethod
    def _fingers_up(landmarks: Any) -> list[bool]:
        return [
            abs(landmarks[4].x - landmarks[5].x) > 0.06,
            landmarks[8].y < landmarks[6].y,
            landmarks[12].y < landmarks[10].y,
            landmarks[16].y < landmarks[14].y,
            landmarks[20].y < landmarks[18].y,
        ]

    def recognize(self, image: np.ndarray) -> list[Gesture]:
        """Return recognized gestures from a BGR frame."""
        result = self._get_hands().process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
        gestures: list[Gesture] = []
        for hand in result.multi_hand_landmarks or []:
            thumb, index, middle, ring, pinky = self._fingers_up(hand.landmark)
            if all((thumb, index, middle, ring, pinky)):
                name = "Open Palm"
            elif not any((thumb, index, middle, ring, pinky)):
                name = "Closed Fist"
            elif index and not any((middle, ring, pinky)):
                name = "Pointing"
            elif thumb and not any((index, middle, ring, pinky)):
                name = "Thumbs Up"
            elif index and middle and not any((ring, pinky)):
                name = "Victory"
            elif thumb and index and not any((middle, ring, pinky)):
                name = "OK Sign"
            else:
                continue
            gestures.append(Gesture(name, 0.8))
        return gestures
