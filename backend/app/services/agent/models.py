"""Domain models for planning and executing agent tasks."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TaskStatus(StrEnum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentTask(BaseModel):
    """One tool invocation within an execution plan."""

    id: str
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    depends_on: list[str] = Field(default_factory=list)
    timeout_seconds: float = Field(default=30, gt=0, le=300)
    retries: int = Field(default=1, ge=0, le=3)
    status: TaskStatus = TaskStatus.PENDING


class AgentPlan(BaseModel):
    """A dependency-aware tool execution plan."""

    goal: str
    tasks: list[AgentTask]


class ToolObservation(BaseModel):
    """Result or error emitted by a single tool execution."""

    task_id: str
    tool_name: str
    status: TaskStatus
    output: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None


class AgentRequest(BaseModel):
    """Authenticated agent chat or execution request."""

    message: str = Field(min_length=1, max_length=10_000)
    permissions: set[str] = Field(
        default_factory=lambda: {
            "calculator:execute",
            "datetime:execute",
            "search:execute",
            "rag:execute",
            "memory:execute",
            "vision:execute",
            "ocr:execute",
        }
    )
    context: dict[str, Any] = Field(default_factory=dict)


class AgentResponse(BaseModel):
    """Final response produced by the orchestration workflow."""

    request_id: str
    response: str
    plan: AgentPlan
    observations: list[ToolObservation]
    iterations: int
