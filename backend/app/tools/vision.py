"""Bridge agent tool to the existing multimodal image service."""

import base64

from app.services.multimodal.service import MultimodalService
from app.tools.base import Tool


class VisionTool(Tool):
    name, description, permission = (
        "vision",
        "Analyze a base64 image with the configured Vision Language Model.",
        "vision:execute",
    )
    parameters = {"image_base64": "string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        payload = base64.b64decode(arguments["image_base64"], validate=True)
        service = context.get("multimodal_service") or MultimodalService()
        response = service.analyze_image(payload)
        return {
            "analysis": response.structured_output,
            "summary": response.structured_output.get("summary", "Image analyzed."),
        }
