"""Base agent lifecycle contract and specialized adapters."""

from abc import ABC, abstractmethod
from typing import Any

from app.agents.models import AgentStatus, CollaborationTask, TaskResult


class BaseAgent(ABC):
    """Lifecycle interface implemented by every marketplace agent."""

    name: str

    def __init__(self) -> None:
        self.status = AgentStatus.REGISTERED

    async def initialize(self) -> None:
        """Prepare resources without performing user work."""
        self.status = AgentStatus.READY

    @abstractmethod
    async def plan(self, task: CollaborationTask) -> dict[str, Any]:
        """Create agent-local execution details."""

    @abstractmethod
    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        """Perform the assigned task against shared context."""

    async def observe(self, result: TaskResult) -> dict[str, Any]:
        """Expose a result observation to the shared workspace."""
        return result.output

    async def reflect(self, result: TaskResult) -> TaskResult:
        """Allow agent-local validation before reporting."""
        return result

    async def report(self, result: TaskResult) -> TaskResult:
        """Return a final structured result to the supervisor."""
        return result

    async def shutdown(self) -> None:
        """Release agent resources."""
        self.status = AgentStatus.STOPPED


class ContextAgent(BaseAgent):
    """Simple adapter base for agents that require supplied context artifacts."""

    async def plan(self, task: CollaborationTask) -> dict[str, Any]:
        return {"goal": task.goal, "context_keys": sorted(task.context)}


class PlanningAgent(ContextAgent):
    name = "planning"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        from app.services.agent.planner import Planner

        plan = Planner().create_plan(task.goal)
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"plan": plan.model_dump(mode="json")},
            confidence=0.8,
        )


class ReasoningAgent(ContextAgent):
    name = "reasoning"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        from app.services.agent.reasoning import ReasoningService
        from app.services.agent.models import ToolObservation

        observations = [
            ToolObservation(
                task_id=item["task_id"],
                tool_name=item["agent"],
                status="completed" if item["success"] else "failed",
                output=item.get("output", {}),
                error=item.get("error"),
            )
            for item in shared.get("results", [])
        ]
        answer = ReasoningService().synthesize(task.goal, observations)
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"summary": answer},
            confidence=0.7,
        )


class MemoryAgent(ContextAgent):
    name = "memory"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        memory = shared["memory"]
        user_id = shared["user_id"]
        items = await memory.search(user_id, task.goal, limit=8)
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={
                "memories": items,
                "summary": f"Retrieved {len(items)} memory item(s).",
            },
            confidence=0.75,
        )


class VisionAgent(ContextAgent):
    name = "vision"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        import base64
        from app.services.multimodal.service import MultimodalService

        encoded = task.context.get("image_base64")
        if not encoded:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="No image_base64 context supplied.",
            )
        result = MultimodalService().analyze_image(base64.b64decode(encoded))
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output=result.structured_output,
            confidence=result.confidence,
        )


class DocumentAgent(ContextAgent):
    name = "document"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        import base64
        from app.services.multimodal.service import MultimodalService

        encoded, filename = task.context.get("document_base64"), task.context.get(
            "filename", "document.pdf"
        )
        if not encoded:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="No document_base64 context supplied.",
            )
        result = MultimodalService().analyze_document(
            base64.b64decode(encoded), filename
        )
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output=result.structured_output,
            confidence=result.confidence,
        )


class ResearchAgent(ContextAgent):
    name = "research"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        backend = shared.get("search_backend")
        if backend is None:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="No approved search backend is configured.",
            )
        results = await backend.search(task.goal)
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"results": results, "summary": f"Found {len(results)} source(s)."},
            confidence=0.7,
        )


class BrowserAgent(ContextAgent):
    name = "browser"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        client, url = shared.get("browser_client"), task.context.get("url")
        if client is None or not url:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="Browser client and HTTPS URL are required.",
            )
        content = await client.get(url)
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"url": url, "content": content, "summary": f"Fetched {url}."},
            confidence=0.65,
        )


class CodingAgent(ContextAgent):
    name = "coding"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        workspace = shared.get("workspace_root")
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=workspace is not None,
            output={
                "summary": "Coding work requires an explicitly approved workspace and tool permissions.",
                "workspace": workspace,
            },
            confidence=0.5,
            error=(
                None
                if workspace is not None
                else "No approved workspace is configured."
            ),
        )


class ComputerAgent(ContextAgent):
    name = "computer"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        service = shared.get("computer_service")
        if service is None:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="Computer service is not available.",
            )
        result = await service.execute(task.context["request"])
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output=result.model_dump(mode="json"),
            confidence=0.7,
        )


class VoiceAgent(ContextAgent):
    name = "voice"

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        transcript = task.context.get("transcript")
        if transcript is None:
            return TaskResult(
                task_id=task.id,
                agent=self.name,
                success=False,
                error="Voice transcript input is required.",
            )
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=True,
            output={"transcript": transcript, "summary": str(transcript)},
            confidence=0.9,
        )


class RemoteAgent(ContextAgent):
    """Marketplace agent that delegates execution to an approved HTTP endpoint."""

    def __init__(self, name: str, endpoint: str) -> None:
        super().__init__()
        self.name, self._endpoint = name, endpoint

    async def execute(
        self, task: CollaborationTask, shared: dict[str, Any]
    ) -> TaskResult:
        import httpx

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                self._endpoint,
                json={"task": task.model_dump(mode="json"), "context": shared},
            )
            response.raise_for_status()
            payload = response.json()
        return TaskResult(
            task_id=task.id,
            agent=self.name,
            success=bool(payload.get("success", True)),
            output=dict(payload.get("output", {})),
            confidence=float(payload.get("confidence", 0.5)),
            error=payload.get("error"),
        )
