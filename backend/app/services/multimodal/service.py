"""Application service coordinating multimodal analysis, cache, and providers."""

import asyncio
import hashlib
import time
from collections.abc import Callable
from typing import Any
from uuid import uuid4

import cv2
import numpy as np
from loguru import logger

from app.services.multimodal.cache import MultimodalCache
from app.services.multimodal.document import DocumentProcessor
from app.services.multimodal.image_processor import ImageProcessor
from app.services.multimodal.parser import OCRParser
from app.services.multimodal.prompts import (
    CHART_EXPLANATION,
    DOCUMENT_SUMMARY,
    IMAGE_DESCRIPTION,
    SCREENSHOT_EXPLANATION,
    UI_DESCRIPTION,
)
from app.services.multimodal.provider import VisionProvider, get_vision_provider
from app.services.multimodal.response import MultimodalResponse
from app.services.multimodal.document_parser import DocumentParser


class MultimodalService:
    """Use provider-neutral analysis paths for images, screenshots, and documents."""

    def __init__(
        self,
        provider: VisionProvider | None = None,
        cache: MultimodalCache | None = None,
        image_processor: ImageProcessor | None = None,
        ocr_parser: OCRParser | None = None,
        document_processor: DocumentProcessor | None = None,
    ) -> None:
        self._provider = provider or get_vision_provider()
        self._cache = cache or MultimodalCache()
        self._images = image_processor or ImageProcessor()
        self._ocr = ocr_parser or OCRParser()
        self._doc_parser = DocumentParser()
        self._documents = document_processor or DocumentProcessor(self._images)

    @property
    def provider_name(self) -> str:
        """Return the selected provider identifier for response metadata."""
        return self._provider.name

    def _analyze(self, operation: str, image: bytes, prompt: str) -> MultimodalResponse:
        started, request_id = time.perf_counter(), str(uuid4())
        cache_payload = operation.encode() + image + prompt.encode()
        cached = self._cache.get(operation, cache_payload)
        if cached is not None:
            return MultimodalResponse(
                request_id=request_id,
                processing_time=time.perf_counter() - started,
                provider=self._provider.name,
                tokens_used=int(cached.get("tokens_used", 0)),
                confidence=float(cached.get("confidence", 0.5)),
                structured_output=cached["structured_output"],
                cached=True,
            )
        try:
            result = self._provider.analyze(image, prompt)
        except Exception:
            logger.exception("Multimodal provider {} failed", self._provider.name)
            raise
        confidence = float(result.content.get("confidence", 0.5))
        output = MultimodalResponse(
            request_id=request_id,
            processing_time=time.perf_counter() - started,
            provider=self._provider.name,
            tokens_used=result.tokens_used,
            confidence=max(0.0, min(1.0, confidence)),
            structured_output=result.content,
        )
        self._cache.set(
            operation,
            cache_payload,
            {
                "tokens_used": output.tokens_used,
                "confidence": output.confidence,
                "structured_output": output.structured_output,
            },
        )
        logger.info(
            "Multimodal {} completed provider={} latency={:.3f}s",
            operation,
            self._provider.name,
            output.processing_time,
        )
        return output

    def analyze_image(self, payload: bytes) -> MultimodalResponse:
        """Analyze an uploaded image using the image-understanding prompt."""
        return self._analyze(
            "image", self._images.normalize(payload), IMAGE_DESCRIPTION
        )

    def analyze_screenshot(self, payload: bytes) -> MultimodalResponse:
        """Explain a desktop or application screenshot."""
        image = self._images.normalize(payload)
        return self._analyze("screenshot", image, SCREENSHOT_EXPLANATION)

    def analyze_chart(self, payload: bytes) -> MultimodalResponse:
        """Detect chart semantics, trends, and outliers using the VLM."""
        return self._analyze(
            "chart", self._images.normalize(payload), CHART_EXPLANATION
        )

    def analyze_ui(self, payload: bytes) -> MultimodalResponse:
        """Recognize UI controls and actionable screen state."""
        return self._analyze("ui", self._images.normalize(payload), UI_DESCRIPTION)

    def extract_ocr(self, payload: bytes) -> MultimodalResponse:
        """Extract structured OCR output from an image with PaddleOCR."""
        started, request_id = time.perf_counter(), str(uuid4())
        image = self._images.normalize(payload)
        cached = self._cache.get("ocr", image)
        if cached is not None:
            return MultimodalResponse(
                request_id=request_id,
                processing_time=time.perf_counter() - started,
                provider="paddleocr",
                tokens_used=0,
                confidence=float(cached.get("confidence", 0.5)),
                structured_output=cached["structured_output"],
                cached=True,
            )
        matrix = cv2.imdecode(np.frombuffer(image, dtype=np.uint8), cv2.IMREAD_COLOR)
        if matrix is None:
            raise ValueError("Unable to decode normalized image for OCR.")
        extraction = self._ocr.extract(matrix)
        document = None
        if extraction["text"].strip():
            try:
                document = self._doc_parser.parse(extraction["text"])
            except Exception:
                logger.exception("Document parsing failed.")
        structured_output = {
            "ocr": extraction,
            "document": document,
        }
        confidences = [line["confidence"] for line in extraction["lines"]]
        confidence = sum(confidences) / len(confidences) if confidences else 0.0
        self._cache.set(
            "ocr", image, {"confidence": confidence, "structured_output": structured_output}
        )
        return MultimodalResponse(
            request_id=request_id,
            processing_time=time.perf_counter() - started,
            provider="paddleocr",
            tokens_used=0,
            confidence=confidence,
            structured_output=structured_output,
        )

    def analyze_document(self, payload: bytes, filename: str) -> MultimodalResponse:
        """Combine native text, page previews, OCR, and vision-language analysis."""
        pages, native_text = self._documents.extract(payload, filename)
        if pages:
            response = self._analyze("document", pages[0], DOCUMENT_SUMMARY)
            response.structured_output["pages_analyzed"] = len(pages)
        else:
            preview = self._documents.render_text_preview(native_text)
            response = self._analyze(
                "document",
                preview,
                DOCUMENT_SUMMARY + "\nNative text:\n" + native_text[:12000],
            )
        response.structured_output["native_text"] = native_text
        response.structured_output["embeddings"] = self._text_embedding(native_text)
        return response

    @staticmethod
    def _text_embedding(text: str, dimensions: int = 32) -> list[float]:
        """Create a deterministic hashed lexical embedding for document indexing fallback."""
        vector = [0.0] * dimensions
        for token in text.lower().split():
            index = int(hashlib.sha256(token.encode()).hexdigest(), 16) % dimensions
            vector[index] += 1.0
        magnitude = sum(value * value for value in vector) ** 0.5
        return [value / magnitude for value in vector] if magnitude else vector


class DocumentJobRegistry:
    """Track cancellable BackgroundTasks document jobs in process memory."""

    def __init__(self) -> None:
        self._cancelled: set[str] = set()
        self._results: dict[str, MultimodalResponse] = {}

    def cancel(self, request_id: str) -> bool:
        """Mark a queued job cancelled; workers check this before execution."""
        self._cancelled.add(request_id)
        return True

    async def run(self, request_id: str, task: Callable[[], Any]) -> Any:
        """Execute a sync document task off the event loop unless cancelled."""
        if request_id in self._cancelled:
            return None
        result = await asyncio.to_thread(task)
        if isinstance(result, MultimodalResponse) and request_id not in self._cancelled:
            self._results[request_id] = result.model_copy(
                update={"request_id": request_id}
            )
        return result

    def result(self, request_id: str) -> MultimodalResponse | None:
        """Return the completed result for a background document request."""
        return self._results.get(request_id)


document_jobs = DocumentJobRegistry()
