"""Base contract for permissioned agent tools."""

from abc import ABC, abstractmethod
from typing import Any


class Tool(ABC):
    """A discoverable, explicitly permissioned capability."""

    name: str
    description: str
    parameters: dict[str, Any]
    permission: str

    @abstractmethod
    async def execute(
        self, arguments: dict[str, Any], context: dict[str, Any]
    ) -> dict[str, Any]:
        """Execute the tool with validated arguments and trusted context."""
