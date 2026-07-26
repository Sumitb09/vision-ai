"""Evaluate agent execution observations and suggest recovery actions."""

from dataclasses import dataclass

from app.services.agent.models import ToolObservation


@dataclass(frozen=True)
class Reflection:
    """Outcome of evaluating one execution iteration."""

    successful: bool
    retryable_failures: list[str]
    summary: str


class ReflectionService:
    """Apply deterministic post-execution checks before another iteration."""

    def evaluate(self, observations: list[ToolObservation]) -> Reflection:
        """Identify failed tasks that may be retried by the executor."""
        failures = [
            item.task_id for item in observations if item.status.value == "failed"
        ]
        return Reflection(
            not failures,
            failures,
            (
                "All planned tasks completed."
                if not failures
                else f"{len(failures)} task(s) failed."
            ),
        )
