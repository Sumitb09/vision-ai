"""Authenticated real-time multimodal vision WebSocket endpoint."""

from uuid import uuid4

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from loguru import logger
from pydantic import ValidationError

from app.services.auth.jwt import decode_access_token
from app.websocket.connection import StreamConnection
from app.websocket.events import EventType
from app.websocket.manager import connection_manager
from app.websocket.schemas import FrameEvent, HeartbeatEvent

router = APIRouter(prefix="/vision", tags=["Vision"])


def _extract_token(websocket: WebSocket) -> str | None:
    """Read a bearer token from query string or Authorization header."""
    token = websocket.query_params.get("access_token")
    if token:
        return token
    authorization = websocket.headers.get("authorization", "")
    scheme, _, value = authorization.partition(" ")
    return value if scheme.lower() == "bearer" and value else None


@router.websocket("/stream")
async def vision_stream(websocket: WebSocket) -> None:
    """Receive base64 JPEG frames and emit ordered vision result events.

    Clients reconnect using a fresh WebSocket and the same JWT; server-side
    connection state is intentionally ephemeral and stale frames are dropped.
    """
    token = _extract_token(websocket)
    if token is None:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION, reason="Missing access token"
        )
        return
    try:
        user_id = decode_access_token(token)
    except Exception:
        await websocket.close(
            code=status.WS_1008_POLICY_VIOLATION, reason="Invalid access token"
        )
        return

    connection_id = f"{user_id}:{uuid4()}"
    await connection_manager.connect(connection_id, websocket)
    stream = StreamConnection(connection_id, connection_manager)
    stream.start()
    await connection_manager.send(
        connection_id,
        {
            "event": EventType.CONNECT,
            "data": {"connection_id": connection_id, "user_id": user_id},
        },
    )
    try:
        while True:
            payload = await websocket.receive_json()
            event = payload.get("event") if isinstance(payload, dict) else None
            try:
                if event == EventType.FRAME:
                    frame = FrameEvent.model_validate(payload)
                    accepted = await stream.submit_frame(frame.frame_id, frame.image)
                    if not accepted:
                        logger.debug("Dropped throttled frame for {}", connection_id)
                elif event == EventType.HEARTBEAT:
                    HeartbeatEvent.model_validate(payload)
                    await connection_manager.send(
                        connection_id,
                        {"event": EventType.HEARTBEAT, "data": {"status": "ok"}},
                    )
                else:
                    raise ValueError("Unsupported WebSocket event.")
            except (ValidationError, ValueError) as exc:
                await connection_manager.send(
                    connection_id,
                    {"event": EventType.ERROR, "data": {"message": str(exc)}},
                )
    except WebSocketDisconnect:
        logger.info("Vision stream client disconnected: {}", connection_id)
    finally:
        await stream.close()
        await connection_manager.disconnect(connection_id)
