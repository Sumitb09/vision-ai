"""Build bounded context passed into planning and reasoning layers."""

from typing import Any

from app.database.models.user import User
from app.services.agent.memory import AgentMemory


class ContextBuilder:
    """Collect user identity, conversation history, and working memory."""

    def __init__(self, memory: AgentMemory) -> None:
        self._memory = memory

    async def build(self, user: User, supplied: dict[str, Any]) -> dict[str, Any]:
        """Return safe, size-bounded context for one agent run."""
        history = await self._memory.history(user.id, limit=10)
        preferences = await self._memory.search(user.id, "preference", limit=10)
        return {
            "user": {"id": user.id, "name": user.name, "email": user.email},
            "history": history,
            "preferences": preferences,
            "provided": supplied,
        }
