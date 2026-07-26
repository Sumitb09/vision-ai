"""Redis-backed content-addressed multimodal response cache."""

import hashlib
import json
from typing import Any

from loguru import logger
from redis import Redis

from app.core.config import settings


class MultimodalCache:
    """Cache provider results by request type and content hash."""

    def __init__(self, client: Redis | None = None) -> None:
        self._client = client

    @staticmethod
    def key(operation: str, payload: bytes) -> str:
        """Return a deterministic namespaced cache key."""
        return f"multimodal:{operation}:{hashlib.sha256(payload).hexdigest()}"

    def _redis(self) -> Redis:
        if self._client is None:
            self._client = Redis.from_url(settings.redis_url, decode_responses=True)
        return self._client

    def get(self, operation: str, payload: bytes) -> dict[str, Any] | None:
        """Return a cached response, tolerating an unavailable cache backend."""
        try:
            value = self._redis().get(self.key(operation, payload))
        except Exception as exc:
            logger.warning("Multimodal cache unavailable: {}", exc)
            return None
        if value is None:
            logger.info("Multimodal cache miss: {}", operation)
            return None
        logger.info("Multimodal cache hit: {}", operation)
        return json.loads(value)

    def set(self, operation: str, payload: bytes, response: dict[str, Any]) -> None:
        """Cache a result without failing analysis if Redis is unavailable."""
        try:
            self._redis().setex(
                self.key(operation, payload), settings.cache_ttl, json.dumps(response)
            )
        except Exception as exc:
            logger.warning("Unable to cache multimodal result: {}", exc)
