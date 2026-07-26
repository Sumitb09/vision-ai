"""Passive liveness scoring interface."""

from typing import Protocol
import cv2
import numpy as np


class PassiveLivenessDetector(Protocol):
    def score(self, image: np.ndarray) -> float:
        """Return a normalized live-face score."""


class ImageQualityLivenessDetector:
    """Conservative passive baseline rejecting blank and blurred frames."""

    def score(self, image: np.ndarray) -> float:
        if image.size == 0:
            return 0.0
        variance, sharpness = float(np.var(image)), float(
            cv2.Laplacian(image, cv2.CV_64F).var()
        )
        return min(
            1.0, (min(variance, 500.0) / 500.0 + min(sharpness, 100.0) / 100.0) / 2.0
        )
