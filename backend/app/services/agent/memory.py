"""Short-, working-, conversation-, and long-term agent memory."""

import json
from collections import defaultdict, deque
from typing import Any

from redis import Redis
from sqlalchemy import select

from app.core.config import settings
from app.database.models.agent_memory import AgentMemoryRecord
from app.database.session import SessionLocal


class AgentMemory:
    """Hybrid Redis/PostgreSQL memory repository with graceful Redis fallback."""

    def __init__(self, redis_client: Redis | None = None) -> None:
        self._redis = redis_client
        self._working: dict[int, deque[dict[str, Any]]] = defaultdict(
            lambda: deque(maxlen=30)
        )

    def _client(self) -> Redis:
        if self._redis is None:
            self._redis = Redis.from_url(settings.redis_url, decode_responses=True)
        return self._redis

    async def remember(
        self, user_id: int, key: str, value: Any, kind: str = "fact"
    ) -> None:
        """Store durable memory and update request-local working memory."""
        item = {"key": key, "kind": kind, "value": value}
        self._working[user_id].append(item)
        try:
            self._client().lpush(f"agent:history:{user_id}", json.dumps(item))
            self._client().ltrim(f"agent:history:{user_id}", 0, 99)
        except Exception:
            pass
        with SessionLocal() as session:
            session.add(
                AgentMemoryRecord(
                    user_id=user_id,
                    memory_key=key,
                    kind=kind,
                    content={"value": value},
                    text_content=json.dumps(value, default=str),
                )
            )
            session.commit()

    async def history(self, user_id: int, limit: int = 20) -> list[dict[str, Any]]:
        """Return short-term conversation/tool history, preferring Redis."""
        try:
            values = self._client().lrange(f"agent:history:{user_id}", 0, limit - 1)
            if values:
                return [json.loads(value) for value in values]
        except Exception:
            pass
        return list(self._working[user_id])[-limit:]

    async def search(
        self, user_id: int, query: str, limit: int = 10
    ) -> list[dict[str, Any]]:
        """Search durable memory using portable text matching."""
        with SessionLocal() as session:
            records = session.scalars(
                select(AgentMemoryRecord)
                .where(
                    AgentMemoryRecord.user_id == user_id,
                    AgentMemoryRecord.text_content.ilike(f"%{query}%"),
                )
                .order_by(AgentMemoryRecord.created_at.desc())
                .limit(limit)
            ).all()
        return [
            {
                "key": record.memory_key,
                "kind": record.kind,
                "value": record.content.get("value"),
                "created_at": record.created_at.isoformat(),
            }
            for record in records
        ]
