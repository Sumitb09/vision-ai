"""Deterministic response synthesis for agent observations."""

from app.services.agent.models import ToolObservation


class ReasoningService:
    """Turn verified tool observations into an auditable final response."""

    def synthesize(self, goal: str, observations: list[ToolObservation]) -> str:
        """Summarize completed outputs without exposing internal chain-of-thought."""
        completed = [
            str(item.output.get("summary", item.output))
            for item in observations
            if item.error is None
        ]
        failed = [item.tool_name for item in observations if item.error]
        response = (
            "\n".join(completed) if completed else f"I could not complete: {goal}"
        )
        return response + (
            f"\nUnavailable tools: {', '.join(failed)}." if failed else ""
        )
