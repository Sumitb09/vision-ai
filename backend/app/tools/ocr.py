"""Bridge agent tool to existing PaddleOCR service."""

import base64

from app.services.multimodal.service import MultimodalService
from app.tools.base import Tool


class OCRTool(Tool):
    name, description, permission = (
        "ocr",
        "Extract structured text from a base64 image.",
        "ocr:execute",
    )
    parameters = {"image_base64": "string"}

    async def execute(self, arguments: dict, context: dict) -> dict:
        payload = base64.b64decode(arguments["image_base64"], validate=True)
        service = context.get("multimodal_service") or MultimodalService()
        response = service.extract_ocr(payload)
        return {
            "ocr": response.structured_output,
            "summary": response.structured_output.get("text", "OCR complete."),
        }
