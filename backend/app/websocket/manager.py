"""Concurrent WebSocket connection registry."""

import asyncio
from collections.abc import Iterable

from fastapi import WebSocket
from loguru import logger


class ConnectionManager:
    """Safely register and broadcast to active WebSocket connections."""

    def __init__(self) -> None:
        self._connections: dict[str, WebSocket] = {}
        self._lock = asyncio.Lock()

    async def connect(self, connection_id: str, websocket: WebSocket) -> None:
        """Accept and register a WebSocket connection."""
        await websocket.accept()
        async with self._lock:
            self._connections[connection_id] = websocket
        logger.info("WebSocket connected: {}", connection_id)

    async def disconnect(self, connection_id: str) -> None:
        """Forget a disconnected client."""
        async with self._lock:
            self._connections.pop(connection_id, None)
        logger.info("WebSocket disconnected: {}", connection_id)

    async def send(self, connection_id: str, message: dict) -> None:
        """Send one JSON message if the connection remains registered."""
        websocket = self._connections.get(connection_id)
        if websocket is not None:
            await websocket.send_json(message)

    async def broadcast(
        self, message: dict, recipients: Iterable[str] | None = None
    ) -> None:
        """Broadcast a message, removing sockets that can no longer receive."""
        connection_ids = (
            list(recipients) if recipients is not None else list(self._connections)
        )
        for connection_id in connection_ids:
            try:
                await self.send(connection_id, message)
            except RuntimeError:
                await self.disconnect(connection_id)


connection_manager = ConnectionManager()
