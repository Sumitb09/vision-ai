"""Permissioned email delivery abstraction."""

from app.tools.base import Tool


class EmailTool(Tool):
    name, description, permission = (
        "email",
        "Send email via an injected approved mail gateway.",
        "email:send",
    )
    parameters = {"to": "email", "subject": "string", "body": "string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        gateway = context.get("email_gateway")
        if gateway is None:
            raise RuntimeError("No email gateway is configured.")
        message_id = await gateway.send(**arguments)
        return {
            "message_id": message_id,
            "summary": "Email submitted to delivery gateway.",
        }
