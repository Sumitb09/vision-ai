"""Agent working-memory tool."""

from app.tools.base import Tool


class MemoryTool(Tool):
    name, description, permission = (
        "memory",
        "Store a user-scoped memory fact.",
        "memory:execute",
    )
    parameters = {"key": "string", "value": "JSON value", "kind": "optional string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        await context["memory"].remember(
            context["user_id"],
            str(arguments["key"]),
            arguments["value"],
            str(arguments.get("kind", "fact")),
        )
        return {"summary": "Memory saved."}
