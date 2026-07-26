"""Request-scoped clipboard tool that never accesses server desktop state."""

from app.tools.base import Tool


class ClipboardTool(Tool):
    name, description, permission = (
        "clipboard",
        "Read clipboard content supplied explicitly by the client.",
        "clipboard:read",
    )
    parameters = {}

    async def execute(self, arguments: dict, context: dict) -> dict:
        value = context.get("clipboard")
        if value is None:
            raise RuntimeError("Clipboard content was not supplied by the client.")
        return {"content": value, "summary": "Read client-provided clipboard content."}
