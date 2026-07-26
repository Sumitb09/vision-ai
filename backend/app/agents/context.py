"""Shared collaboration workspace for plans, observations, artifacts, and history."""

import asyncio
from typing import Any


class SharedWorkspace:
    """Concurrency-safe, run-scoped state shared across collaborating agents."""

    def __init__(self, initial: dict[str, Any] | None = None) -> None:
        self._data = initial or {}
        self._lock = asyncio.Lock()

    async def put(self, key: str, value: Any) -> None:
        """Atomically store a shared plan, observation, document, or tool output."""
        async with self._lock:
            self._data[key] = value

    async def append(self, key: str, value: Any) -> None:
        """Atomically append an event to a shared collection."""
        async with self._lock:
            self._data.setdefault(key, []).append(value)

    async def snapshot(self) -> dict[str, Any]:
        """Return a shallow snapshot suitable for agent execution context."""
        async with self._lock:
            return dict(self._data)
