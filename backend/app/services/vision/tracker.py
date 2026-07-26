"""Lightweight, dependency-free object tracking abstraction."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Detection:
    """An object detector output before it is assigned a persistent track id."""

    label: str
    confidence: float
    bbox: tuple[float, float, float, float]


@dataclass
class _Track:
    track_id: int
    label: str
    bbox: tuple[float, float, float, float]
    missed_frames: int = 0


class ObjectTracker:
    """IoU tracker with a BYTETrack-compatible boundary for future replacement."""

    def __init__(
        self, iou_threshold: float = 0.35, max_missed_frames: int = 15
    ) -> None:
        self._iou_threshold = iou_threshold
        self._max_missed_frames = max_missed_frames
        self._next_track_id = 1
        self._tracks: dict[int, _Track] = {}

    @staticmethod
    def _iou(
        left: tuple[float, float, float, float],
        right: tuple[float, float, float, float],
    ) -> float:
        x1, y1 = max(left[0], right[0]), max(left[1], right[1])
        x2, y2 = min(left[2], right[2]), min(left[3], right[3])
        intersection = max(0.0, x2 - x1) * max(0.0, y2 - y1)
        left_area = max(0.0, left[2] - left[0]) * max(0.0, left[3] - left[1])
        right_area = max(0.0, right[2] - right[0]) * max(0.0, right[3] - right[1])
        union = left_area + right_area - intersection
        return 0.0 if union <= 0 else intersection / union

    def update(self, detections: list[Detection]) -> list[tuple[int, Detection]]:
        """Associate detections to tracks and return stable ids in input order."""
        for track in self._tracks.values():
            track.missed_frames += 1
        assigned: set[int] = set()
        output: list[tuple[int, Detection]] = []
        for detection in detections:
            candidates = [
                track
                for track in self._tracks.values()
                if track.label == detection.label and track.track_id not in assigned
            ]
            best = max(
                candidates,
                key=lambda track: self._iou(track.bbox, detection.bbox),
                default=None,
            )
            if (
                best is None
                or self._iou(best.bbox, detection.bbox) < self._iou_threshold
            ):
                best = _Track(self._next_track_id, detection.label, detection.bbox)
                self._tracks[best.track_id] = best
                self._next_track_id += 1
            best.bbox, best.missed_frames = detection.bbox, 0
            assigned.add(best.track_id)
            output.append((best.track_id, detection))
        self._tracks = {
            key: track
            for key, track in self._tracks.items()
            if track.missed_frames <= self._max_missed_frames
        }
        return output
