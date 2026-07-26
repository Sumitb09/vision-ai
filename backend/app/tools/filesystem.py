"""Workspace-confined filesystem tool."""

from pathlib import Path

from app.tools.base import Tool


class FilesystemTool(Tool):
    name, description, permission = (
        "filesystem",
        "Read files inside the configured agent workspace.",
        "filesystem:read",
    )
    parameters = {"path": "relative string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        root = Path(context.get("workspace_root", "/tmp/atlas-agent")).resolve()
        path = (root / str(arguments["path"])).resolve()
        if root not in path.parents and path != root:
            raise PermissionError("Path escapes the agent workspace.")
        content = path.read_text(encoding="utf-8")
        return {
            "path": str(path.relative_to(root)),
            "content": content,
            "summary": f"Read {path.name}.",
        }
