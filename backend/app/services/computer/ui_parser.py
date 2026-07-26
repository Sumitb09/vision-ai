"""Build UI trees from OCR and optional Vision Language Model understanding."""

import asyncio
from typing import Any

import cv2
import numpy as np

from app.services.multimodal.service import MultimodalService
from app.services.multimodal.parser import OCRParser


class UIParser:
    """Fuse OCR geometry and VLM UI analysis into a serializable UI tree."""

    def __init__(
        self, ocr: OCRParser | None = None, multimodal: MultimodalService | None = None
    ) -> None:
        self._ocr = ocr or OCRParser()
        self._multimodal = multimodal

    async def parse(self, image: bytes) -> dict[str, Any]:
        """Extract text-bearing controls and optional semantic screen description."""
        matrix = cv2.imdecode(np.frombuffer(image, dtype=np.uint8), cv2.IMREAD_COLOR)
        if matrix is None:
            raise ValueError("Unable to decode captured screen.")
        ocr = await asyncio.to_thread(self._ocr.extract, matrix)
        nodes = [
            {
                "type": "Text",
                "label": line["text"],
                "bounds": line["bbox"],
                "confidence": line["confidence"],
            }
            for line in ocr["lines"]
        ]
        tree: dict[str, Any] = {
            "type": "Window",
            "children": nodes,
            "text": ocr["text"],
        }
        if self._multimodal is not None:
            analysis = await asyncio.to_thread(self._multimodal.analyze_ui, image)
            tree["semantic"] = analysis.structured_output
        return tree
