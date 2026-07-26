"""Intent routing helpers for supervisor task graph construction."""

from app.agents.models import CollaborationRequest, CollaborationTask
from app.agents.supervisor import SupervisorAgent


class CollaborationRouter:
    """Thin route adapter preserving a testable supervisor planning boundary."""

    def __init__(self, supervisor: SupervisorAgent) -> None:
        self._supervisor = supervisor

    def route(self, request: CollaborationRequest) -> list[CollaborationTask]:
        """Return the specialized agent task graph for a request."""
        return self._supervisor.plan(request)
