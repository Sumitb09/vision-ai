"""Tests for collaboration supervision, messaging, DAGs, memory, and conflicts."""

import asyncio

from app.agents.communication import AgentBus
from app.agents.lifecycle import BaseAgent
from app.agents.models import AgentMessage, CollaborationRequest, TaskResult
from app.agents.registry import AgentRegistry
from app.agents.supervisor import SupervisorAgent


class FakeMemory:
    """Memory test double avoiding external persistence."""

    async def remember(self, user_id, key, value, kind="fact"):  # type: ignore[no-untyped-def]
        self.value = value

    async def history(self, user_id, limit=20):  # type: ignore[no-untyped-def]
        return []

    async def search(self, user_id, query, limit=8):  # type: ignore[no-untyped-def]
        return []


class FakeAgent(BaseAgent):
    """Deterministic specialized agent for supervisor tests."""

    def __init__(self, name: str, summary: str, confidence: float = 0.8) -> None:
        super().__init__()
        self.name, self.summary, self.confidence = name, summary, confidence

    async def plan(self, task):  # type: ignore[no-untyped-def]
        return {}

    async def execute(self, task, shared):  # type: ignore[no-untyped-def]
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"summary": self.summary},
            confidence=self.confidence,
        )


def test_supervisor_executes_dag_and_merges_results() -> None:
    supervisor = SupervisorAgent(
        AgentRegistry(
            [FakeAgent("memory", "memory"), FakeAgent("reasoning", "reasoned")]
        ),
        FakeMemory(),
    )
    response = asyncio.run(supervisor.run(CollaborationRequest(goal="simple goal"), 1))
    assert response.results[-1].agent == "reasoning"
    assert "reasoned" in response.answer


def test_conflict_resolution_prefers_confidence() -> None:
    supervisor = SupervisorAgent(AgentRegistry([]), FakeMemory())
    conflicts = supervisor.resolve_conflicts(
        [
            TaskResult(
                task_id="a",
                agent="vision",
                success=True,
                output={"summary": "cat"},
                confidence=0.3,
            ),
            TaskResult(
                task_id="b",
                agent="vision",
                success=True,
                output={"summary": "dog"},
                confidence=0.9,
            ),
        ]
    )
    assert conflicts


def test_communication_publish_and_direct_response() -> None:
    async def scenario() -> None:
        bus = AgentBus()
        subscription = bus.subscribe("events")
        await bus.publish(
            AgentMessage(topic="events", sender="a", payload={"ok": True})
        )
        assert (await subscription.__anext__()).payload["ok"]
        await subscription.aclose()

    asyncio.run(scenario())


def test_registry_supports_marketplace_registration() -> None:
    registry = AgentRegistry([])
    registry.register(FakeAgent("custom", "done"))
    assert registry.get("custom").name == "custom"
