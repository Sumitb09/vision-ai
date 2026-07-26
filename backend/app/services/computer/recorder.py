"""Structured audit recorder for computer-use actions."""

from datetime import UTC, datetime
from typing import Any

from loguru import logger


class ActionRecorder:
    """Record timestamped actions and outcomes for review and replay planning."""

    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []

    def record(
        self,
        action: str,
        arguments: dict[str, Any],
        outcome: str,
        screenshot: str | None = None,
    ) -> dict[str, Any]:
        """Append a JSON-safe action audit record."""
        event = {
            "timestamp": datetime.now(UTC).isoformat(),
            "tool": "computer",
            "action": action,
            "arguments": arguments,
            "outcome": outcome,
            "screenshot": screenshot,
        }
        self._events.append(event)
        logger.info("Computer action recorded: {} outcome={}", action, outcome)
        return event

    def replay(self) -> list[dict[str, Any]]:
        """Return recorded actions for an explicitly authorized replay workflow."""
        return list(self._events)
