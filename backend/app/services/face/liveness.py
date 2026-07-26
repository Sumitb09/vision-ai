"""Unified passive and active liveness verification."""

from dataclasses import dataclass
import numpy as np
from loguru import logger
from app.core.config import settings
from app.services.face.anti_spoof import (
    ImageQualityLivenessDetector,
    PassiveLivenessDetector,
)
from app.services.face.blink import BlinkDetector


@dataclass(frozen=True)
class LivenessResult:
    passed: bool
    score: float
    blink_detected: bool = False


class LivenessService:
    """Combine passive anti-spoof scoring with optional active blink verification."""

    def __init__(
        self,
        detector: PassiveLivenessDetector | None = None,
        threshold: float | None = None,
        blink_detector: BlinkDetector | None = None,
    ) -> None:
        self._detector, self._threshold = detector or ImageQualityLivenessDetector(), (
            settings.liveness_threshold if threshold is None else threshold
        )
        self._blink_detector = blink_detector

        logger.info("Liveness threshold: {}", self._threshold)

    def verify(self, image: np.ndarray) -> LivenessResult:
        score = max(0.0, min(1.0, float(self._detector.score(image))))
        result = LivenessResult(score >= self._threshold, score)
        logger.info(
            "Passive liveness evaluated: passed={}, score={:.3f}", result.passed, score
        )
        return result

    def verify_active_frame(self, frame: np.ndarray) -> LivenessResult:
        """Evaluate passive liveness and retain blink state for an active challenge.

        A caller should require a result with ``blink_detected=True`` after a
        challenge sequence; the passive score is always required as well.
        """
        passive = self.verify(frame)
        detector = self._blink_detector or BlinkDetector()
        self._blink_detector = detector
        blink_detected, _ = detector.process(frame)
        return LivenessResult(
            passed=passive.passed and blink_detected,
            score=passive.score,
            blink_detected=blink_detected,
        )
