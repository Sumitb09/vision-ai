"""In-process asynchronous publish/subscribe collaboration message bus."""

import asyncio
from collections import defaultdict
from collections.abc import AsyncIterator

from app.agents.models import AgentMessage


class AgentBus:
    """Topic and direct-message bus; replaceable with Redis/NATS at deployment scale."""

    def __init__(self) -> None:
        self._topics: dict[str, list[asyncio.Queue[AgentMessage]]] = defaultdict(list)
        self._inboxes: dict[str, asyncio.Queue[AgentMessage]] = {}

    def subscribe(self, topic: str) -> AsyncIterator[AgentMessage]:
        """Subscribe to a topic as an async iterator."""
        queue: asyncio.Queue[AgentMessage] = asyncio.Queue()
        self._topics[topic].append(queue)

        async def messages() -> AsyncIterator[AgentMessage]:
            try:
                while True:
                    yield await queue.get()
            finally:
                self._topics[topic].remove(queue)

        return messages()

    async def publish(self, message: AgentMessage) -> None:
        """Publish a message to all subscribers of its topic."""
        for queue in list(self._topics[message.topic]):
            await queue.put(message)

    async def broadcast(self, sender: str, topic: str, payload: dict) -> None:
        """Convenience method for broadcast publication."""
        await self.publish(AgentMessage(topic=topic, sender=sender, payload=payload))

    async def direct_message(self, message: AgentMessage) -> None:
        """Deliver a message to one agent inbox."""
        if message.recipient is None:
            raise ValueError("Direct messages require a recipient.")
        await self._inboxes.setdefault(message.recipient, asyncio.Queue()).put(message)

    async def request(
        self,
        sender: str,
        recipient: str,
        topic: str,
        payload: dict,
        timeout: float = 30,
    ) -> AgentMessage:
        """Send a request and await a correlation-matched response."""
        correlation_id = f"{sender}:{recipient}:{id(payload)}"
        await self.direct_message(
            AgentMessage(
                topic=topic,
                sender=sender,
                recipient=recipient,
                correlation_id=correlation_id,
                payload=payload,
            )
        )
        inbox = self._inboxes.setdefault(sender, asyncio.Queue())
        while True:
            response = await asyncio.wait_for(inbox.get(), timeout)
            if response.correlation_id == correlation_id:
                return response

    async def response(self, request: AgentMessage, sender: str, payload: dict) -> None:
        """Reply to an agent request using its correlation id."""
        await self.direct_message(
            AgentMessage(
                topic=f"{request.topic}.response",
                sender=sender,
                recipient=request.sender,
                correlation_id=request.correlation_id,
                payload=payload,
            )
        )
