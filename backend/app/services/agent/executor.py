"""Async dependency-aware agent plan executor."""

import asyncio

from app.services.agent.models import AgentPlan, TaskStatus, ToolObservation
from app.tools.registry import ToolRegistry


class PlanExecutor:
    """Execute independent tasks concurrently after dependencies complete."""

    def __init__(self, tools: ToolRegistry) -> None:
        self._tools = tools

    async def _run_task(self, task, permissions: set[str], context: dict) -> ToolObservation:  # type: ignore[no-untyped-def]
        last_error: Exception | None = None
        for _ in range(task.retries + 1):
            try:
                task.status = TaskStatus.RUNNING
                tool = self._tools.get(task.tool_name, permissions)
                output = await asyncio.wait_for(
                    tool.execute(task.arguments, context), timeout=task.timeout_seconds
                )
                task.status = TaskStatus.COMPLETED
                return ToolObservation(
                    task_id=task.id,
                    tool_name=task.tool_name,
                    status=TaskStatus.COMPLETED,
                    output=output,
                )
            except asyncio.CancelledError:
                task.status = TaskStatus.CANCELLED
                raise
            except Exception as exc:
                last_error = exc
        task.status = TaskStatus.FAILED
        return ToolObservation(
            task_id=task.id,
            tool_name=task.tool_name,
            status=TaskStatus.FAILED,
            error=str(last_error),
        )

    async def execute(
        self, plan: AgentPlan, permissions: set[str], context: dict
    ) -> list[ToolObservation]:
        """Run a dependency graph, cancelling dependent work after failed prerequisites."""
        remaining = {task.id: task for task in plan.tasks}
        results: dict[str, ToolObservation] = {}
        while remaining:
            ready = [
                task
                for task in remaining.values()
                if all(dependency in results for dependency in task.depends_on)
            ]
            if not ready:
                raise ValueError("Plan contains unresolved or cyclic dependencies.")
            runnable = [
                task
                for task in ready
                if all(
                    results[item].status == TaskStatus.COMPLETED
                    for item in task.depends_on
                )
            ]
            for task in ready:
                if task not in runnable:
                    task.status = TaskStatus.CANCELLED
                    results[task.id] = ToolObservation(
                        task_id=task.id,
                        tool_name=task.tool_name,
                        status=TaskStatus.CANCELLED,
                        error="A dependency failed.",
                    )
                    remaining.pop(task.id)
            if runnable:
                observations = await asyncio.gather(
                    *(self._run_task(task, permissions, context) for task in runnable)
                )
                for observation in observations:
                    results[observation.task_id] = observation
                    remaining.pop(observation.task_id)
        return [results[task.id] for task in plan.tasks]
