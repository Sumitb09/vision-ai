"""Tool discovery and authorization registry."""

from app.tools.base import Tool
from app.tools.browser import BrowserTool
from app.tools.calculator import CalculatorTool
from app.tools.clipboard import ClipboardTool
from app.tools.datetime_tool import DateTimeTool
from app.tools.email import EmailTool
from app.tools.filesystem import FilesystemTool
from app.tools.memory import MemoryTool
from app.tools.ocr import OCRTool
from app.tools.rag import RAGTool
from app.tools.search import SearchTool
from app.tools.terminal import TerminalTool
from app.tools.vision import VisionTool


class ToolRegistry:
    """Discover built-ins and enforce requested per-tool permissions."""

    def __init__(self, tools: list[Tool] | None = None) -> None:
        items = tools or [
            FilesystemTool(),
            BrowserTool(),
            TerminalTool(),
            SearchTool(),
            CalculatorTool(),
            DateTimeTool(),
            EmailTool(),
            ClipboardTool(),
            VisionTool(),
            OCRTool(),
            RAGTool(),
            MemoryTool(),
        ]
        self._tools = {tool.name: tool for tool in items}

    def metadata(self) -> list[dict]:
        """Expose tool metadata for API clients and planners."""
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "permission": tool.permission,
            }
            for tool in self._tools.values()
        ]

    def get(self, name: str, permissions: set[str]) -> Tool:
        """Return an authorized tool or a clear permission error."""
        tool = self._tools.get(name)
        if tool is None:
            raise KeyError(f"Unknown tool: {name}")
        if tool.permission not in permissions:
            raise PermissionError(f"Permission denied: {tool.permission}")
        return tool
