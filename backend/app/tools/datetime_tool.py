"""Current UTC datetime tool."""

from datetime import UTC, datetime

from app.tools.base import Tool


class DateTimeTool(Tool):
    name, description, permission = (
        "datetime",
        "Get the current UTC date and time.",
        "datetime:execute",
    )
    parameters = {}

    async def execute(self, arguments: dict, context: dict) -> dict:
        value = datetime.now(UTC).isoformat()
        return {"datetime": value, "summary": f"Current UTC time: {value}"}
