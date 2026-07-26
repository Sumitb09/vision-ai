"""Tests for WebSocket protocol helpers and vision service boundaries."""

import base64

import cv2
import numpy as np
from fastapi.testclient import TestClient

from app.main import app
from app.services.auth.jwt import create_access_token
from app.services.vision.gesture import GestureRecognizer
from app.services.vision.object_detection import ObjectDetector
from app.services.vision.scene import SceneUnderstandingService
from app.services.vision.tracker import Detection, ObjectTracker
from app.websocket.connection import FrameDecoder


def _encoded_jpeg() -> str:
    image = np.full((10, 10, 3), 127, dtype=np.uint8)
    success, encoded = cv2.imencode(".jpg", image)
    assert success
    return base64.b64encode(encoded.tobytes()).decode()


def test_websocket_connection_and_heartbeat() -> None:
    with TestClient(app) as client:
        token = create_access_token(1)
        with client.websocket_connect(
            f"/api/v1/vision/stream?access_token={token}"
        ) as socket:
            assert socket.receive_json()["event"] == "connect"
            socket.send_json({"event": "heartbeat"})
            assert socket.receive_json() == {
                "event": "heartbeat",
                "data": {"status": "ok"},
            }


def test_frame_decoder_decodes_and_compresses_jpeg() -> None:
    frame = FrameDecoder.decode(_encoded_jpeg())
    assert frame.shape == (10, 10, 3)
    assert FrameDecoder.compress(frame).startswith(b"\xff\xd8")


def test_object_detector_maps_yolo_boxes() -> None:
    detector = ObjectDetector()
    box = type(
        "Box",
        (),
        {
            "xyxy": [type("Tensor", (), {"tolist": lambda self: [1, 2, 3, 4]})()],
            "cls": [type("Tensor", (), {"item": lambda self: 0})()],
            "conf": [type("Tensor", (), {"item": lambda self: 0.9})()],
        },
    )()
    result = type("Result", (), {"names": {0: "person"}, "boxes": [box]})()
    detector._model = type(
        "Model", (), {"predict": lambda self, *args, **kwargs: [result]}
    )()
    detection = detector.detect(np.zeros((2, 2, 3), dtype=np.uint8))[0]
    assert detection == Detection("person", 0.9, (1.0, 2.0, 3.0, 4.0))


def test_gesture_recognition_returns_empty_without_hands() -> None:
    recognizer = GestureRecognizer()
    recognizer._hands = type(
        "Hands",
        (),
        {
            "process": lambda self, image: type(
                "Result", (), {"multi_hand_landmarks": None}
            )()
        },
    )()
    assert recognizer.recognize(np.zeros((2, 2, 3), dtype=np.uint8)) == []


def test_tracker_keeps_ids_across_frames() -> None:
    tracker = ObjectTracker()
    first = tracker.update([Detection("person", 0.9, (0, 0, 10, 10))])[0][0]
    second = tracker.update([Detection("person", 0.9, (1, 1, 11, 11))])[0][0]
    assert first == second


def test_scene_parser_counts_common_objects() -> None:
    summary = SceneUnderstandingService().summarize(
        [
            Detection("person", 1, (0, 0, 1, 1)),
            Detection("laptop", 1, (0, 0, 1, 1)),
            Detection("chair", 1, (0, 0, 1, 1)),
        ]
    )
    assert (summary.people, summary.laptops, summary.chairs, summary.scene) == (
        1,
        1,
        1,
        "Office",
    )
