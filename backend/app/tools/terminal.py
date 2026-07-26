"""Explicitly disabled-by-default terminal tool."""

from app.tools.base import Tool


class TerminalTool(Tool):
    name, description, permission = (
        "terminal",
        "Execute allowlisted maintenance commands when enabled.",
        "terminal:execute",
    )
    parameters = {"command": "list of strings"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        raise PermissionError("Terminal execution is disabled by policy.")
