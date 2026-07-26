"""Typed WebSocket event payloads."""

from typing import Any, Literal

from pydantic import BaseModel, Field

from app.websocket.events import EventType


class ClientEvent(BaseModel):
    """Base client message."""

    event: EventType


class FrameEvent(ClientEvent):
    """Base64 JPEG video frame message."""

    event: Literal[EventType.FRAME]
    frame_id: str = Field(min_length=1, max_length=128)
    image: str = Field(min_length=1)


class HeartbeatEvent(ClientEvent):
    """Client liveness heartbeat."""

    event: Literal[EventType.HEARTBEAT]


class ServerEvent(BaseModel):
    """Base server message."""

    event: EventType
    data: dict[str, Any] = Field(default_factory=dict)


class ErrorEvent(ServerEvent):
    """Structured protocol error response."""

    event: Literal[EventType.ERROR] = EventType.ERROR
    data: dict[str, str]
