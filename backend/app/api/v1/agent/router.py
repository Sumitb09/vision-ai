"""Authenticated agent REST, SSE, and WebSocket interfaces."""

import json
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.responses import StreamingResponse

from app.database.models.user import User
from app.database.session import SessionLocal
from app.services.agent.models import AgentRequest, AgentResponse
from app.services.agent.orchestrator import AgentOrchestrator
from app.services.auth.jwt import CurrentUser, decode_access_token

router = APIRouter(prefix="/agent", tags=["Agent"])


def get_agent_orchestrator() -> AgentOrchestrator:
    """Inject the application agent coordinator."""
    return AgentOrchestrator()


OrchestratorDependency = Annotated[AgentOrchestrator, Depends(get_agent_orchestrator)]


@router.post("/chat", response_model=AgentResponse)
async def chat(
    request: AgentRequest, user: CurrentUser, orchestrator: OrchestratorDependency
) -> AgentResponse:
    """Plan and execute a conversational agent request."""
    return await orchestrator.run(request, user)


@router.post("/execute", response_model=AgentResponse)
async def execute(
    request: AgentRequest, user: CurrentUser, orchestrator: OrchestratorDependency
) -> AgentResponse:
    """Execute a fully permissioned multi-step agent request."""
    return await orchestrator.run(request, user)


@router.post("/tools")
async def tools(_: CurrentUser, orchestrator: OrchestratorDependency) -> list[dict]:
    """List discoverable tool metadata and required permissions."""
    return orchestrator.tool_metadata()


@router.get("/history")
async def history(
    user: CurrentUser, orchestrator: OrchestratorDependency
) -> list[dict]:
    """Return the authenticated user's short-term agent history."""
    return await orchestrator.history(user.id)


@router.post("/stream")
async def stream(
    request: AgentRequest, user: CurrentUser, orchestrator: OrchestratorDependency
) -> StreamingResponse:
    """Stream agent planning, tool observations, and final result using SSE."""

    async def events():
        async for event in orchestrator.stream(request, user):
            yield f"event: {event['event']}\ndata: {json.dumps(event['data'])}\n\n"

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.websocket("/stream/ws")
async def websocket_stream(websocket: WebSocket) -> None:
    """Stream agent execution events over an authenticated WebSocket."""
    token = websocket.query_params.get("access_token")
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    try:
        user_id = decode_access_token(token)
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if user is None:
                raise ValueError("User not found")
            session.expunge(user)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
    await websocket.accept()
    orchestrator = AgentOrchestrator()
    try:
        while True:
            request = AgentRequest.model_validate(await websocket.receive_json())
            async for event in orchestrator.stream(request, user):
                await websocket.send_json(event)
    except WebSocketDisconnect:
        return
    except ValueError as exc:
        await websocket.send_json({"event": "error", "data": {"message": str(exc)}})
