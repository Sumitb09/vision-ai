"""Provider abstraction for configurable vision language models."""

import base64
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from app.core.config import settings


@dataclass(frozen=True)
class ProviderResult:
    """Normalized output returned by all vision providers."""

    content: dict[str, Any]
    tokens_used: int


class VisionProvider(ABC):
    """Contract implemented by every Vision Language Model provider."""

    name: str

    @abstractmethod
    def analyze(self, image: bytes, prompt: str) -> ProviderResult:
        """Analyze an image and return provider-neutral structured content."""

    @staticmethod
    def parse_json(value: str) -> dict[str, Any]:
        """Parse JSON responses while retaining non-conforming provider output."""
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError:
            return {"summary": value, "confidence": 0.5}
        return (
            parsed
            if isinstance(parsed, dict)
            else {"result": parsed, "confidence": 0.5}
        )


class OpenAIVisionProvider(VisionProvider):
    """GPT-4.1 Vision provider using the official OpenAI Python client."""

    name = "gpt-4.1-vision"

    def analyze(self, image: bytes, prompt: str) -> ProviderResult:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise RuntimeError(
                "The openai package is required for GPT vision."
            ) from exc
        if not settings.vision_api_key:
            raise RuntimeError("VISION_API_KEY is required for GPT vision.")
        client = OpenAI(
            api_key=settings.vision_api_key, base_url=settings.vision_base_url
        )
        data_url = "data:image/jpeg;base64," + base64.b64encode(image).decode("ascii")
        response = client.chat.completions.create(
            model=settings.vision_model,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": data_url}},
                    ],
                }
            ],
        )
        content = response.choices[0].message.content or "{}"
        tokens = response.usage.total_tokens if response.usage else 0
        return ProviderResult(self.parse_json(content), tokens)


class GeminiVisionProvider(VisionProvider):
    """Gemini 2.5 Flash provider using google-genai."""

    name = "gemini-2.5-flash"

    def analyze(self, image: bytes, prompt: str) -> ProviderResult:
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError(
                "The google-genai package is required for Gemini vision."
            ) from exc
        if not settings.vision_api_key:
            raise RuntimeError("VISION_API_KEY is required for Gemini vision.")
        client = genai.Client(api_key=settings.vision_api_key)
        response = client.models.generate_content(
            model=settings.vision_model or "gemini-2.5-flash",
            contents=[
                prompt,
                types.Part.from_bytes(data=image, mime_type="image/jpeg"),
            ],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        usage = getattr(response, "usage_metadata", None)
        tokens = int(getattr(usage, "total_token_count", 0) or 0)
        return ProviderResult(self.parse_json(response.text or "{}"), tokens)


class QwenVisionProvider(OpenAIVisionProvider):
    """Qwen2.5-VL provider through a compatible Qwen deployment endpoint."""

    name = "qwen2.5-vl"

    def analyze(self, image: bytes, prompt: str) -> ProviderResult:
        if not settings.vision_base_url:
            raise RuntimeError("VISION_BASE_URL is required for Qwen2.5-VL.")
        return super().analyze(image, prompt)


@lru_cache(maxsize=1)
def get_vision_provider() -> VisionProvider:
    """Resolve the environment-selected provider without application code changes."""
    providers: dict[str, type[VisionProvider]] = {
        "gpt-4.1-vision": OpenAIVisionProvider,
        "gemini-2.5-flash": GeminiVisionProvider,
        "qwen2.5-vl": QwenVisionProvider,
    }
    provider_type = providers.get(settings.vision_provider.lower())
    if provider_type is None:
        raise ValueError(f"Unsupported VISION_PROVIDER: {settings.vision_provider}")
    return provider_type()
