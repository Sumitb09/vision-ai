"""Per-client asynchronous frame streaming workers."""

import asyncio
import base64
import binascii
import time
from contextlib import suppress

import cv2
import numpy as np
from loguru import logger

from app.core.config import settings
from app.services.vision.pipeline import VisionPipeline
from app.websocket.events import EventType
from app.websocket.manager import ConnectionManager


class FrameDecoder:
    """Validate, decode, resize, and JPEG-compress client frames."""

    @staticmethod
    def decode(encoded_image: str) -> np.ndarray:
        """Decode a bounded base64 JPEG frame into a BGR OpenCV array."""
        payload = encoded_image.split(",", maxsplit=1)[-1].strip()
        if len(payload) > settings.max_frame_bytes * 4 // 3 + 8:
            raise ValueError("Frame exceeds maximum size.")
        try:
            raw = base64.b64decode(payload, validate=True)
        except (ValueError, binascii.Error) as exc:
            raise ValueError("Frame image must be valid base64.") from exc
        if len(raw) > settings.max_frame_bytes:
            raise ValueError("Frame exceeds maximum size.")
        frame = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
        if frame is None:
            raise ValueError("Frame is not a valid JPEG image.")
        height, width = frame.shape[:2]
        if width > settings.frame_width or height > settings.frame_height:
            scale = min(settings.frame_width / width, settings.frame_height / height)
            frame = cv2.resize(
                frame,
                (int(width * scale), int(height * scale)),
                interpolation=cv2.INTER_AREA,
            )
        return frame

    @staticmethod
    def compress(frame: np.ndarray, quality: int = 85) -> bytes:
        """JPEG-compress a frame for efficient in-process video handling."""
        success, compressed = cv2.imencode(
            ".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, quality]
        )
        if not success:
            raise ValueError("Frame compression failed.")
        return compressed.tobytes()


class StreamConnection:
    """Own bounded queues and independent decode, inference, and response workers."""

    def __init__(
        self,
        connection_id: str,
        manager: ConnectionManager,
        pipeline: VisionPipeline | None = None,
    ) -> None:
        self.connection_id = connection_id
        self._manager = manager
        self._pipeline = pipeline or VisionPipeline()
        self._raw_frames: asyncio.Queue[tuple[str, str]] = asyncio.Queue(
            settings.max_queue_size
        )
        self._decoded_frames: asyncio.Queue[tuple[str, np.ndarray]] = asyncio.Queue(
            settings.max_queue_size
        )
        self._results: asyncio.Queue[dict] = asyncio.Queue(settings.max_queue_size)
        self._tasks: list[asyncio.Task[None]] = []
        self._last_frame_at = 0.0

    def start(self) -> None:
        """Start the worker tasks once the socket has been accepted."""
        self._tasks = [
            asyncio.create_task(
                self._decode_worker(), name=f"decode-{self.connection_id}"
            ),
            asyncio.create_task(
                self._inference_worker(), name=f"inference-{self.connection_id}"
            ),
            asyncio.create_task(
                self._response_worker(), name=f"response-{self.connection_id}"
            ),
        ]

    async def close(self) -> None:
        """Cancel workers without leaving pending tasks behind."""
        for task in self._tasks:
            task.cancel()
        for task in self._tasks:
            with suppress(asyncio.CancelledError):
                await task

    async def submit_frame(self, frame_id: str, image: str) -> bool:
        """Queue a frame, dropping stale frames when backpressure occurs."""
        min_interval = 1 / settings.max_fps
        now = time.monotonic()
        if now - self._last_frame_at < min_interval:
            return False
        self._last_frame_at = now
        if self._raw_frames.full():
            with suppress(asyncio.QueueEmpty):
                self._raw_frames.get_nowait()
        self._raw_frames.put_nowait((frame_id, image))
        return True

    async def _put_latest(self, queue: asyncio.Queue, value: object) -> None:
        if queue.full():
            with suppress(asyncio.QueueEmpty):
                queue.get_nowait()
        await queue.put(value)

    async def _decode_worker(self) -> None:
        while True:
            frame_id, image = await self._raw_frames.get()
            try:
                frame = await asyncio.to_thread(FrameDecoder.decode, image)
                await asyncio.to_thread(FrameDecoder.compress, frame)
                await self._put_latest(self._decoded_frames, (frame_id, frame))
            except ValueError as exc:
                await self._put_latest(
                    self._results,
                    {
                        "event": EventType.ERROR,
                        "data": {"message": str(exc), "frame_id": frame_id},
                    },
                )
            finally:
                self._raw_frames.task_done()

    async def _inference_worker(self) -> None:
        while True:
            frame_id, frame = await self._decoded_frames.get()
            try:
                result = await self._pipeline.process(frame_id, frame)
                await self._put_latest(
                    self._results, {"event": EventType.RESULT, "data": result.__dict__}
                )
            except Exception:
                logger.exception(
                    "Vision inference failed for connection {}", self.connection_id
                )
                await self._put_latest(
                    self._results,
                    {
                        "event": EventType.ERROR,
                        "data": {
                            "message": "Vision inference failed.",
                            "frame_id": frame_id,
                        },
                    },
                )
            finally:
                self._decoded_frames.task_done()

    async def _response_worker(self) -> None:
        while True:
            message = await self._results.get()
            try:
                await self._manager.send(self.connection_id, message)
            finally:
                self._results.task_done()
