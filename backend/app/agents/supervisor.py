"""Supervisor agent coordinating DAG delegation, conflict resolution, and recovery."""

import asyncio
import time
from collections.abc import AsyncIterator
from uuid import uuid4

from prometheus_client import Counter, Histogram

from app.agents.context import SharedWorkspace
from app.agents.models import (
    CollaborationRequest,
    CollaborationResponse,
    CollaborationTask,
    TaskResult,
)
from app.agents.registry import AgentRegistry
from app.agents.lifecycle import BaseAgent
from app.services.agent.memory import AgentMemory

AGENT_DURATION = Histogram(
    "atlas_agent_duration_seconds", "Specialized agent execution duration", ["agent"]
)
AGENT_RESULTS = Counter(
    "atlas_agent_results_total", "Specialized agent result count", ["agent", "success"]
)


class SupervisorAgent:
    """Plan specialized work, execute ready DAG nodes in parallel, and merge evidence."""

    def __init__(
        self, registry: AgentRegistry | None = None, memory: AgentMemory | None = None
    ) -> None:
        self._registry = registry or AgentRegistry()
        self._memory = memory or AgentMemory()
        self._initialized = False

    async def initialize(self) -> None:
        """Initialize the agent marketplace before the first collaborative run."""
        if not self._initialized:
            await self._registry.initialize()
            self._initialized = True

    def register(self, agent: BaseAgent) -> None:
        """Register a new marketplace agent without modifying supervisor logic."""
        self._registry.register(agent)

    def status(self) -> list[dict[str, str]]:
        """Return current registered agent lifecycle states."""
        return self._registry.status()

    async def history(self, user_id: int) -> list[dict]:
        """Return user-scoped collaboration history from existing long-term memory."""
        return await self._memory.history(user_id)

    def plan(self, request: CollaborationRequest) -> list[CollaborationTask]:
        """Create a dependency graph tailored to goal text and supplied artifacts."""
        text, context = request.goal.lower(), request.context
        tasks = [
            CollaborationTask(
                id="memory", agent="memory", goal=request.goal, context=context
            )
        ]
        if "document_base64" in context or any(
            word in text for word in ("pdf", "document", "invoice", "receipt")
        ):
            tasks.append(
                CollaborationTask(
                    id="document", agent="document", goal=request.goal, context=context
                )
            )
        if "image_base64" in context or any(
            word in text for word in ("image", "screen", "photo", "chart")
        ):
            tasks.append(
                CollaborationTask(
                    id="vision", agent="vision", goal=request.goal, context=context
                )
            )
        if any(word in text for word in ("research", "latest", "find", "search")):
            tasks.append(
                CollaborationTask(
                    id="research", agent="research", goal=request.goal, context=context
                )
            )
        if any(word in text for word in ("browser", "website", "url")):
            tasks.append(
                CollaborationTask(
                    id="browser", agent="browser", goal=request.goal, context=context
                )
            )
        if any(word in text for word in ("computer", "desktop", "click", "type")):
            tasks.append(
                CollaborationTask(
                    id="computer", agent="computer", goal=request.goal, context=context
                )
            )
        tasks.append(
            CollaborationTask(
                id="reasoning",
                agent="reasoning",
                goal=request.goal,
                depends_on=[task.id for task in tasks],
                context=context,
            )
        )
        return tasks

    async def _execute_task(
        self, task: CollaborationTask, workspace: SharedWorkspace
    ) -> TaskResult:
        agent = self._registry.get(task.agent)
        started = time.perf_counter()
        try:
            result = await agent.execute(task, await workspace.snapshot())
            result = await agent.reflect(result)
            result = await agent.report(result)
        except Exception as exc:
            result = TaskResult(
                task_id=task.id, agent=task.agent, success=False, error=str(exc)
            )
        AGENT_DURATION.labels(task.agent).observe(time.perf_counter() - started)
        AGENT_RESULTS.labels(task.agent, str(result.success).lower()).inc()
        await workspace.append("results", result.model_dump(mode="json"))
        return result

    async def run(
        self, request: CollaborationRequest, user_id: int
    ) -> CollaborationResponse:
        """Execute a task DAG with parallel ready nodes and conflict-aware result merge."""
        await self.initialize()
        workspace = SharedWorkspace(
            {"user_id": user_id, "memory": self._memory, **request.context}
        )
        tasks, pending, results = self.plan(request), {}, []
        pending = {task.id: task for task in tasks}
        while pending:
            completed = {result.task_id: result for result in results}
            ready = [
                task
                for task in pending.values()
                if all(dependency in completed for dependency in task.depends_on)
            ]
            if not ready:
                raise ValueError("Collaboration task graph contains a cycle.")
            batch = await asyncio.gather(
                *(self._execute_task(task, workspace) for task in ready)
            )
            results.extend(batch)
            for task in ready:
                pending.pop(task.id)
        conflicts = self.resolve_conflicts(results)
        answer = self.merge_results(request.goal, results, conflicts)
        await self._memory.remember(
            user_id,
            "collaboration",
            {
                "goal": request.goal,
                "answer": answer,
                "results": [result.model_dump(mode="json") for result in results],
            },
            "conversation",
        )
        return CollaborationResponse(
            run_id=str(uuid4()),
            goal=request.goal,
            answer=answer,
            results=results,
            conflicts=conflicts,
        )

    def resolve_conflicts(self, results: list[TaskResult]) -> list[str]:
        """Detect conflicting summaries and prefer higher-confidence evidence."""
        summaries: dict[str, TaskResult] = {}
        conflicts = []
        for result in results:
            summary = str(result.output.get("summary", ""))
            if not result.success or not summary:
                continue
            if summary in summaries:
                continue
            for existing_summary, existing in summaries.items():
                if existing_summary != summary and existing.agent == result.agent:
                    winner = max((existing, result), key=lambda item: item.confidence)
                    conflicts.append(
                        f"Conflicting {result.agent} evidence resolved in favor of confidence {winner.confidence:.2f}."
                    )
            summaries[summary] = result
        return conflicts

    @staticmethod
    def merge_results(
        goal: str, results: list[TaskResult], conflicts: list[str]
    ) -> str:
        """Merge successful agent evidence into a concise, auditable answer."""
        observations = [
            str(result.output.get("summary", result.output))
            for result in results
            if result.success
        ]
        failures = [result.agent for result in results if not result.success]
        answer = "\n".join(observations) or f"No agent completed the goal: {goal}"
        if conflicts:
            answer += "\n" + " ".join(conflicts)
        if failures:
            answer += f"\nUnavailable agents: {', '.join(failures)}."
        return answer

    async def stream(
        self, request: CollaborationRequest, user_id: int
    ) -> AsyncIterator[dict]:
        """Emit planning, delegation, partial, and final supervisor events."""
        tasks = self.plan(request)
        yield {
            "event": "planning",
            "data": {"tasks": [task.model_dump(mode="json") for task in tasks]},
        }
        for task in tasks:
            yield {
                "event": "delegation",
                "data": {"task_id": task.id, "agent": task.agent},
            }
        result = await self.run(request, user_id)
        for partial in result.results:
            yield {"event": "agent_status", "data": partial.model_dump(mode="json")}
        yield {"event": "final", "data": result.model_dump(mode="json")}
