"""Authenticated, confirmation-gated Computer Use API."""

import base64
import json
from collections.abc import AsyncIterator
from functools import lru_cache
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse

from app.services.auth.jwt import CurrentUser
from app.services.computer.controller import ComputerController
from app.services.computer.executor import ComputerExecutor
from app.services.computer.permissions import ComputerPermissionError
from app.services.computer.planner import ComputerPlanner
from app.services.computer.state import (
    ActionType,
    ComputerRequest,
    ComputerResult,
    UIAction,
)

router = APIRouter(prefix="/computer", tags=["Computer Use"])


class ComputerService:
    """Coordinate goal planning and safe desktop action execution."""

    def __init__(
        self,
        executor: ComputerExecutor | None = None,
        planner: ComputerPlanner | None = None,
    ) -> None:
        self._executor = executor or ComputerExecutor(ComputerController())
        self._planner = planner or ComputerPlanner()

    async def execute(self, request: ComputerRequest) -> ComputerResult:
        """Plan a goal when needed and execute its actions in order."""
        task_id = str(uuid4())
        actions = request.actions or self._planner.plan(request.goal)
        self._executor.set_active_task(task_id)
        try:
            records = await self._executor.execute_plan(
                actions, request.goal, request.confirmed
            )
            return ComputerResult(
                task_id=task_id, state=self._executor.state, actions=records
            )
        finally:
            self._executor.set_active_task(None)

    async def stream(self, request: ComputerRequest) -> AsyncIterator[dict]:
        """Yield progress and action events suitable for SSE clients."""
        yield {"event": "planning", "data": {"goal": request.goal}}
        result = await self.execute(request)
        for action in result.actions:
            yield {"event": "action", "data": action}
        yield {"event": "complete", "data": result.model_dump(mode="json")}

    async def screenshot(self) -> str:
        """Capture a PNG screenshot as base64 for API transport."""
        return base64.b64encode(await self._executor.screenshot()).decode("ascii")

    @property
    def state(self):
        """Expose current state snapshot."""
        return self._executor.state


@lru_cache(maxsize=1)
def get_computer_service() -> ComputerService:
    """Provide the process-wide controller owner for persistent state tracking."""
    return ComputerService()


ComputerDependency = Annotated[ComputerService, Depends(get_computer_service)]


def _permission_error(exc: ComputerPermissionError) -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))


@router.post("/execute", response_model=ComputerResult)
async def execute(
    request: ComputerRequest, _: CurrentUser, service: ComputerDependency
) -> ComputerResult:
    """Execute a confirmation-gated desktop action plan."""
    try:
        return await service.execute(request)
    except ComputerPermissionError as exc:
        raise _permission_error(exc) from exc


@router.post("/click", response_model=ComputerResult)
async def click(
    x: int, y: int, _: CurrentUser, service: ComputerDependency, confirmed: bool = False
) -> ComputerResult:
    """Perform a single left-click action."""
    try:
        return await service.execute(
            ComputerRequest(
                goal="Click",
                actions=[UIAction(action=ActionType.CLICK, arguments={"x": x, "y": y})],
                confirmed=confirmed,
            )
        )
    except ComputerPermissionError as exc:
        raise _permission_error(exc) from exc


@router.post("/type", response_model=ComputerResult)
async def type_text(
    text: str, _: CurrentUser, service: ComputerDependency, confirmed: bool = False
) -> ComputerResult:
    """Type text into the currently focused desktop control."""
    try:
        return await service.execute(
            ComputerRequest(
                goal="Type text",
                actions=[UIAction(action=ActionType.TYPE, arguments={"text": text})],
                confirmed=confirmed,
            )
        )
    except ComputerPermissionError as exc:
        raise _permission_error(exc) from exc


@router.post("/screenshot")
async def screenshot(_: CurrentUser, service: ComputerDependency) -> dict[str, str]:
    """Capture the desktop screenshot without mutating desktop state."""
    return {"image_base64": await service.screenshot()}


@router.get("/state")
async def state(_: CurrentUser, service: ComputerDependency) -> dict:
    """Return current cursor, focus, clipboard, and active task state."""
    return service.state.model_dump()


@router.post("/stream")
async def stream(
    request: ComputerRequest, _: CurrentUser, service: ComputerDependency
) -> StreamingResponse:
    """Stream planning, tool action, and completion progress using SSE."""

    async def events() -> AsyncIterator[str]:
        try:
            async for event in service.stream(request):
                yield f"event: {event['event']}\ndata: {json.dumps(event['data'])}\n\n"
        except ComputerPermissionError as exc:
            yield f"event: error\ndata: {json.dumps({'message': str(exc)})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")
