"""Domain models for multi-agent collaboration."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class AgentStatus(StrEnum):
    REGISTERED = "registered"
    INITIALIZING = "initializing"
    READY = "ready"
    RUNNING = "running"
    FAILED = "failed"
    STOPPED = "stopped"


class CollaborationTask(BaseModel):
    """A DAG node delegated to one specialized agent."""

    id: str
    agent: str
    goal: str
    depends_on: list[str] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)


class TaskResult(BaseModel):
    """A specialized agent's structured observation and confidence."""

    task_id: str
    agent: str
    success: bool
    output: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    error: str | None = None


class CollaborationRequest(BaseModel):
    """User request submitted to the supervisor agent."""

    goal: str = Field(min_length=1, max_length=10_000)
    context: dict[str, Any] = Field(default_factory=dict)


class CollaborationResponse(BaseModel):
    """Final merged multi-agent response."""

    run_id: str
    goal: str
    answer: str
    results: list[TaskResult]
    conflicts: list[str] = Field(default_factory=list)


class AgentMessage(BaseModel):
    """Event-driven message exchanged between agents."""

    topic: str
    sender: str
    recipient: str | None = None
    correlation_id: str | None = None
    payload: dict[str, Any] = Field(default_factory=dict)
