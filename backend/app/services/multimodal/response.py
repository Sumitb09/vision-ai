"""Typed multimodal analysis response models."""

from typing import Any

from pydantic import BaseModel, Field


class MultimodalResponse(BaseModel):
    """Consistent response envelope for all multimodal endpoints."""

    request_id: str
    processing_time: float = Field(ge=0)
    provider: str
    tokens_used: int = Field(ge=0)
    confidence: float = Field(ge=0, le=1)
    structured_output: dict[str, Any]
    cached: bool = False
    status: str = "completed"
