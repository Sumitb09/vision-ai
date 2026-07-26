"""WebSocket protocol event names."""

from enum import StrEnum


class EventType(StrEnum):
    """Events accepted and emitted by the vision stream endpoint."""

    CONNECT = "connect"
    DISCONNECT = "disconnect"
    FRAME = "frame"
    RESULT = "result"
    HEARTBEAT = "heartbeat"
    ERROR = "error"
