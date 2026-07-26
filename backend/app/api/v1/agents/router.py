"""Authenticated REST and SSE APIs for multi-agent collaboration."""

import json
from functools import lru_cache
from typing import Annotated, AsyncIterator

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import AnyHttpUrl, BaseModel, Field

from app.agents.lifecycle import RemoteAgent
from app.agents.models import CollaborationRequest, CollaborationResponse
from app.agents.supervisor import SupervisorAgent
from app.services.auth.jwt import CurrentUser

router = APIRouter(prefix="/agents", tags=["Multi-Agent Collaboration"])


@lru_cache(maxsize=1)
def get_supervisor() -> SupervisorAgent:
    """Provide the process-wide initialized marketplace supervisor."""
    return SupervisorAgent()


SupervisorDependency = Annotated[SupervisorAgent, Depends(get_supervisor)]


class RegisterAgentRequest(BaseModel):
    """Registration request for an approved remote marketplace agent."""

    name: str = Field(pattern="^[a-z][a-z0-9_-]{2,63}$")
    endpoint: AnyHttpUrl


@router.post("/run", response_model=CollaborationResponse)
async def run(
    request: CollaborationRequest, user: CurrentUser, supervisor: SupervisorDependency
) -> CollaborationResponse:
    """Run a supervisor-coordinated multi-agent DAG for the user goal."""
    return await supervisor.run(request, user.id)


@router.post("/register")
async def register(
    request: RegisterAgentRequest, _: CurrentUser, supervisor: SupervisorDependency
) -> dict[str, str]:
    """Register a remote agent endpoint through the marketplace registry."""
    try:
        supervisor.register(RemoteAgent(request.name, str(request.endpoint)))
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"name": request.name, "status": "registered"}


@router.get("/status")
async def status(
    _: CurrentUser, supervisor: SupervisorDependency
) -> list[dict[str, str]]:
    """Return lifecycle status for all marketplace agents."""
    return supervisor.status()


@router.get("/history")
async def history(user: CurrentUser, supervisor: SupervisorDependency) -> list[dict]:
    """Return user-scoped collaboration events from existing memory."""
    return await supervisor.history(user.id)


@router.post("/stream")
async def stream(
    request: CollaborationRequest, user: CurrentUser, supervisor: SupervisorDependency
) -> StreamingResponse:
    """Stream plan, delegation, partial status, and final merged response via SSE."""

    async def events() -> AsyncIterator[str]:
        async for event in supervisor.stream(request, user.id):
            yield f"event: {event['event']}\ndata: {json.dumps(event['data'])}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
