"""End-to-end agent workflow orchestration and event streaming."""

from collections.abc import AsyncIterator
from uuid import uuid4

from app.database.models.user import User
from app.services.agent.context import ContextBuilder
from app.services.agent.executor import PlanExecutor
from app.services.agent.memory import AgentMemory
from app.services.agent.models import AgentRequest, AgentResponse
from app.services.agent.planner import Planner
from app.services.agent.reasoning import ReasoningService
from app.services.agent.reflection import ReflectionService
from app.tools.registry import ToolRegistry


class AgentOrchestrator:
    """Coordinate plan, execution, observation, reflection, memory, and response."""

    def __init__(
        self,
        planner: Planner | None = None,
        tools: ToolRegistry | None = None,
        memory: AgentMemory | None = None,
        reasoning: ReasoningService | None = None,
        reflection: ReflectionService | None = None,
    ) -> None:
        self._planner = planner or Planner()
        self._tools = tools or ToolRegistry()
        self._memory = memory or AgentMemory()
        self._reasoning = reasoning or ReasoningService()
        self._reflection = reflection or ReflectionService()

    async def run(self, request: AgentRequest, user: User) -> AgentResponse:
        """Run the complete agent workflow for an authenticated user."""
        plan = self._planner.create_plan(request.message)
        context = await ContextBuilder(self._memory).build(user, request.context)
        context.update({"user_id": user.id, "memory": self._memory})
        observations = await PlanExecutor(self._tools).execute(
            plan, request.permissions, context
        )
        reflection = self._reflection.evaluate(observations)
        response = self._reasoning.synthesize(request.message, observations)
        await self._memory.remember(
            user.id,
            "conversation",
            {
                "request": request.message,
                "response": response,
                "successful": reflection.successful,
            },
            "conversation",
        )
        return AgentResponse(
            request_id=str(uuid4()),
            response=response,
            plan=plan,
            observations=observations,
            iterations=1,
        )

    def tool_metadata(self) -> list[dict]:
        """Expose discovery metadata without leaking the registry implementation."""
        return self._tools.metadata()

    async def history(self, user_id: int) -> list[dict]:
        """Return user-scoped conversation and tool history."""
        return await self._memory.history(user_id)

    async def stream(self, request: AgentRequest, user: User) -> AsyncIterator[dict]:
        """Yield safe progress events for SSE or WebSocket transport."""
        yield {"event": "planning", "data": {"message": request.message}}
        result = await self.run(request, user)
        for observation in result.observations:
            yield {"event": "tool", "data": observation.model_dump(mode="json")}
        yield {"event": "final", "data": result.model_dump(mode="json")}
