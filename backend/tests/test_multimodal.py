"""Unit and API tests for the multimodal Vision AI module."""

import io

from fastapi.testclient import TestClient
from PIL import Image

from app.api.v1.multimodal.router import get_multimodal_service
from app.main import app
from app.services.auth.jwt import get_current_user
from app.services.multimodal.cache import MultimodalCache
from app.services.multimodal.parser import OCRParser
from app.services.multimodal.provider import ProviderResult, VisionProvider
from app.services.multimodal.service import MultimodalService


class FakeProvider(VisionProvider):
    """Provider test double with a deterministic structured response."""

    name = "fake"

    def analyze(self, image: bytes, prompt: str) -> ProviderResult:
        return ProviderResult({"summary": prompt[:10], "confidence": 0.9}, 12)


class FakeRedis:
    """Minimal Redis-compatible in-memory test cache."""

    def __init__(self) -> None:
        self.data: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        return self.data.get(key)

    def setex(self, key: str, ttl: int, value: str) -> None:
        self.data[key] = value


class FakeOCR(OCRParser):
    """Deterministic OCR parser used without a Paddle model runtime."""

    def extract(self, image):  # type: ignore[no-untyped-def]
        return {
            "text": "TOTAL 12",
            "paragraphs": ["TOTAL 12"],
            "headings": ["TOTAL 12"],
            "numbers": ["12"],
            "tables": [],
            "lines": [{"text": "TOTAL 12", "confidence": 0.9, "bbox": []}],
        }


def _image_bytes() -> bytes:
    image = Image.new("RGB", (20, 20), "blue")
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def _service() -> MultimodalService:
    return MultimodalService(
        provider=FakeProvider(),
        cache=MultimodalCache(FakeRedis()),
        ocr_parser=FakeOCR(),
    )


def test_provider_contract_and_image_analysis() -> None:
    response = _service().analyze_image(_image_bytes())
    assert response.provider == "fake"
    assert response.tokens_used == 12
    assert response.structured_output["confidence"] == 0.9


def test_cache_reuses_image_analysis() -> None:
    service = _service()
    service.analyze_image(_image_bytes())
    assert service.analyze_image(_image_bytes()).cached


def test_screenshot_and_ocr_analysis() -> None:
    service = _service()
    assert (
        service.analyze_screenshot(_image_bytes()).structured_output["confidence"]
        == 0.9
    )
    assert service.extract_ocr(_image_bytes()).structured_output["numbers"] == ["12"]


def test_document_analysis_for_png() -> None:
    response = _service().analyze_document(_image_bytes(), "document.png")
    assert response.structured_output["pages_analyzed"] == 1
    assert len(response.structured_output["embeddings"]) == 32


def test_multimodal_image_api() -> None:
    app.dependency_overrides[get_multimodal_service] = _service
    app.dependency_overrides[get_current_user] = lambda: object()
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/multimodal/image",
                files={"file": ("image.png", _image_bytes(), "image/png")},
                headers={"Authorization": "Bearer ignored"},
            )
        assert response.status_code == 200
        assert response.json()["provider"] == "fake"
    finally:
        app.dependency_overrides.clear()
