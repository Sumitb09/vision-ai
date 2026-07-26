"""Tests for planning, permissions, execution, and agent API integration."""

import asyncio
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.api.v1.agent.router import get_agent_orchestrator
from app.main import app
from app.services.agent.executor import PlanExecutor
from app.services.agent.models import AgentPlan, AgentRequest, AgentTask, TaskStatus
from app.services.agent.orchestrator import AgentOrchestrator
from app.services.agent.planner import Planner
from app.services.auth.jwt import get_current_user
from app.tools.registry import ToolRegistry


class FakeMemory:
    """In-memory agent memory double."""

    def __init__(self) -> None:
        self.entries: list[dict] = []

    async def remember(self, user_id, key, value, kind="fact"):  # type: ignore[no-untyped-def]
        self.entries.append({"key": key, "value": value, "kind": kind})

    async def history(self, user_id, limit=20):  # type: ignore[no-untyped-def]
        return self.entries[-limit:]

    async def search(self, user_id, query, limit=10):  # type: ignore[no-untyped-def]
        return []


def test_planner_selects_calculator() -> None:
    plan = Planner().create_plan("calculate 2 + 2")
    assert plan.tasks[0].tool_name == "calculator"


def test_executor_runs_authorized_calculator() -> None:
    plan = AgentPlan(
        goal="math",
        tasks=[
            AgentTask(
                id="one", tool_name="calculator", arguments={"expression": "2 + 3"}
            )
        ],
    )
    results = asyncio.run(
        PlanExecutor(ToolRegistry()).execute(plan, {"calculator:execute"}, {})
    )
    assert results[0].status == TaskStatus.COMPLETED
    assert results[0].output["value"] == 5


def test_executor_rejects_ungranted_tool_permission() -> None:
    plan = AgentPlan(
        goal="math",
        tasks=[
            AgentTask(
                id="one", tool_name="calculator", arguments={"expression": "2 + 3"}
            )
        ],
    )
    results = asyncio.run(PlanExecutor(ToolRegistry()).execute(plan, set(), {}))
    assert results[0].status == TaskStatus.FAILED


def test_orchestrator_persists_conversation_memory() -> None:
    memory = FakeMemory()
    orchestrator = AgentOrchestrator(memory=memory)
    user = SimpleNamespace(id=1, name="Ada", email="ada@example.com")
    response = asyncio.run(
        orchestrator.run(AgentRequest(message="calculate 4 + 5"), user)
    )
    assert response.observations[0].output["value"] == 9
    assert memory.entries


def test_agent_tools_api() -> None:
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(
        id=1, name="Ada", email="ada@example.com"
    )
    app.dependency_overrides[get_agent_orchestrator] = lambda: AgentOrchestrator(
        memory=FakeMemory()
    )
    try:
        with TestClient(app) as client:
            response = client.post("/api/v1/agent/tools")
        assert response.status_code == 200
        assert any(item["name"] == "calculator" for item in response.json())
    finally:
        app.dependency_overrides.clear()
