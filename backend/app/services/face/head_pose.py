"""Head-pose estimation with OpenCV solvePnP."""

from dataclasses import dataclass
import cv2
import numpy as np


@dataclass(frozen=True)
class HeadPose:
    pitch: float
    yaw: float
    roll: float


class HeadPoseEstimator:
    _MODEL_POINTS = np.array(
        [
            (0, 0, 0),
            (0, -330, -65),
            (-225, 170, -135),
            (225, 170, -135),
            (-150, -150, -125),
            (150, -150, -125),
        ],
        dtype=np.float64,
    )

    def estimate(self, image: np.ndarray, image_points: np.ndarray) -> HeadPose:
        if image_points.shape != (6, 2):
            raise ValueError("Head-pose estimation requires six 2D landmarks.")
        height, width = image.shape[:2]
        camera = np.array(
            [[width, 0, width / 2], [0, width, height / 2], [0, 0, 1]], dtype=np.float64
        )
        ok, rotation, _ = cv2.solvePnP(
            self._MODEL_POINTS,
            image_points.astype(np.float64),
            camera,
            np.zeros((4, 1)),
        )
        if not ok:
            raise ValueError("Unable to estimate head pose.")
        angles, *_ = cv2.RQDecomp3x3(cv2.Rodrigues(rotation)[0])
        return HeadPose(float(angles[0]), float(angles[1]), float(angles[2]))
