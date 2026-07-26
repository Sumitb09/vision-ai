"""Tests for permission-gated desktop computer-use services."""

import asyncio
from types import SimpleNamespace

from fastapi.testclient import TestClient
from PIL import Image

from app.api.v1.computer.router import ComputerService, get_computer_service
from app.main import app
from app.services.auth.jwt import get_current_user
from app.services.computer.controller import ComputerController
from app.services.computer.executor import ComputerExecutor
from app.services.computer.permissions import ComputerPermissionError
from app.services.computer.planner import ComputerPlanner
from app.services.computer.state import ActionType, ComputerRequest, UIAction


class FakeDesktop:
    """Desktop backend double that records interaction calls."""

    def __init__(self) -> None:
        self.calls: list[tuple] = []

    def position(self):
        return SimpleNamespace(x=0, y=0)

    def moveTo(self, x, y, duration=0):
        self.calls.append(("move", x, y, duration))

    def click(self, x=None, y=None, clicks=1, button="left"):
        self.calls.append(("click", x, y, clicks, button))

    def dragTo(self, x, y, duration=0, button="left"):
        self.calls.append(("drag", x, y, duration, button))

    def write(self, text, interval=0):
        self.calls.append(("type", text))

    def hotkey(self, *keys):
        self.calls.append(("hotkey", *keys))

    def scroll(self, clicks):
        self.calls.append(("scroll", clicks))

    def screenshot(self):
        return Image.new("RGB", (4, 4), "white")


def _service() -> tuple[ComputerService, FakeDesktop]:
    desktop = FakeDesktop()
    return ComputerService(ComputerExecutor(ComputerController(desktop))), desktop


def test_mouse_and_keyboard_executor() -> None:
    service, desktop = _service()
    result = asyncio.run(
        service.execute(
            ComputerRequest(
                goal="edit",
                actions=[
                    UIAction(action=ActionType.CLICK, arguments={"x": 3, "y": 4}),
                    UIAction(action=ActionType.TYPE, arguments={"text": "hello"}),
                ],
            )
        )
    )
    assert len(result.actions) == 2
    assert desktop.calls[0] == ("click", 3, 4, 1, "left")
    assert desktop.calls[1] == ("type", "hello")


def test_delete_is_denied_without_confirmation_or_policy() -> None:
    service, _ = _service()
    request = ComputerRequest(
        goal="delete",
        actions=[
            UIAction(action=ActionType.FILE_DELETE, arguments={"path": "file.txt"})
        ],
    )
    try:
        asyncio.run(service.execute(request))
    except ComputerPermissionError:
        pass
    else:
        raise AssertionError("Expected destructive action denial")


def test_computer_planner_observes_unknown_goal() -> None:
    assert ComputerPlanner().plan("organize desktop")[0].action == ActionType.SCREENSHOT


def test_computer_state_api() -> None:
    service, _ = _service()
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id=1)
    app.dependency_overrides[get_computer_service] = lambda: service
    try:
        with TestClient(app) as client:
            response = client.get("/api/v1/computer/state")
        assert response.status_code == 200
        assert response.json()["cursor_x"] == 0
    finally:
        app.dependency_overrides.clear()
