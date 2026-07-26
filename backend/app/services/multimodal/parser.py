"""PaddleOCR extraction and deterministic text structure parsing."""

from functools import lru_cache
from typing import Any

import numpy as np

from app.core.config import settings


class OCRParser:
    """Extract OCR lines, basic headings, numeric data, and table-like rows."""

    @staticmethod
    @lru_cache(maxsize=1)
    def _engine() -> Any:
        try:
            from paddleocr import PaddleOCR
        except ImportError as exc:
            raise RuntimeError("PaddleOCR is required for OCR analysis.") from exc
        return PaddleOCR(lang=settings.ocr_language, use_angle_cls=True)

    def extract(self, image: np.ndarray) -> dict[str, Any]:
        result = self._engine().ocr(image, cls=True)
        
        if not result or result[0] is None:
            return {
            "text": "",
            "paragraphs": [],
            "headings": [],
            "numbers": [],
            "tables": [],
            "lines": [],
            }

        rows = result[0]

        lines = [
            {
            "text": item[1][0],
            "confidence": float(item[1][1]),
            "bbox": item[0],
            }
            for item in rows
        ]

        text = "\n".join(line["text"] for line in lines)

        headings = [
            line["text"]
            for line in lines
            if len(line["text"]) < 100 and line["text"].isupper()
        ]

        numbers = [
            token
            for token in text.replace(",", " ").split()
            if any(ch.isdigit() for ch in token)
        ]

        tables = [
            line
            for line in lines
            if len(line["text"].split()) >= 3
            and any(ch.isdigit() for ch in line["text"])
        ]

        return {
        "text": text,
        "paragraphs": [line["text"] for line in lines],
        "headings": headings,
        "numbers": numbers,
        "tables": tables,
        "lines": lines,
        }