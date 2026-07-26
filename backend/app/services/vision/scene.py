"""Structured scene understanding derived from detected objects."""

from collections import Counter
from dataclasses import dataclass

from app.services.vision.tracker import Detection


@dataclass(frozen=True)
class SceneSummary:
    """Counts and a concise scene category."""

    people: int
    phones: int
    laptops: int
    chairs: int
    scene: str


class SceneUnderstandingService:
    """Create deterministic scene summaries from object labels."""

    def summarize(self, detections: list[Detection]) -> SceneSummary:
        """Classify the scene using common COCO object classes."""
        counts = Counter(detection.label.lower() for detection in detections)
        people, phones, laptops, chairs = (
            counts["person"],
            counts["cell phone"],
            counts["laptop"],
            counts["chair"],
        )
        if laptops or phones:
            scene = "Office"
        elif chairs and people:
            scene = "Meeting room"
        elif people:
            scene = "People"
        else:
            scene = "Unknown"
        return SceneSummary(people, phones, laptops, chairs, scene)
