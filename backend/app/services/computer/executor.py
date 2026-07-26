"""Execute permissioned computer-use action plans."""

import asyncio
import shutil
import zipfile
from pathlib import Path
from typing import Any

from app.services.computer.controller import ComputerController
from app.services.computer.permissions import ComputerPermissionPolicy
from app.services.computer.recorder import ActionRecorder
from app.services.computer.state import ActionType, ComputerState, UIAction


class ComputerExecutor:
    """Dispatch UI actions serially and capture a complete audit trail."""

    def __init__(
        self,
        controller: ComputerController,
        permissions: ComputerPermissionPolicy | None = None,
        recorder: ActionRecorder | None = None,
        workspace_root: Path | None = None,
    ) -> None:
        self._controller = controller
        self._permissions = permissions or ComputerPermissionPolicy()
        self._recorder = recorder or ActionRecorder()
        self._workspace_root = (workspace_root or Path("/tmp/atlas-computer")).resolve()
        self._state = ComputerState()

    @property
    def state(self) -> ComputerState:
        """Return the latest tracked computer state."""
        return self._state.model_copy()

    def set_active_task(self, task_id: str | None) -> None:
        """Update the currently executing task identifier."""
        self._state.active_task = task_id

    async def screenshot(self) -> bytes:
        """Capture a screenshot through the owned desktop controller."""
        return await self._controller.screenshot()

    def _workspace_path(self, value: str) -> Path:
        path = (self._workspace_root / value).resolve()
        if path != self._workspace_root and self._workspace_root not in path.parents:
            raise PermissionError("File operation escapes the configured workspace.")
        return path

    async def execute(
        self, action: UIAction, goal: str, confirmed: bool
    ) -> dict[str, Any]:
        """Authorize and execute one action, returning its audit record."""
        self._permissions.authorize(action, goal, confirmed)
        arguments = action.arguments
        if action.action == ActionType.MOVE:
            await self._controller.move(
                int(arguments["x"]),
                int(arguments["y"]),
                float(arguments.get("duration", 0.2)),
            )
            self._state.cursor_x, self._state.cursor_y = int(arguments["x"]), int(
                arguments["y"]
            )
        elif action.action in {
            ActionType.CLICK,
            ActionType.DOUBLE_CLICK,
            ActionType.RIGHT_CLICK,
        }:
            clicks = 2 if action.action == ActionType.DOUBLE_CLICK else 1
            button = "right" if action.action == ActionType.RIGHT_CLICK else "left"
            await self._controller.click(
                int(arguments["x"]), int(arguments["y"]), clicks, button
            )
            self._state.cursor_x, self._state.cursor_y = int(arguments["x"]), int(
                arguments["y"]
            )
        elif action.action == ActionType.DRAG:
            await self._controller.drag(
                int(arguments["x"]),
                int(arguments["y"]),
                float(arguments.get("duration", 0.3)),
            )
        elif action.action == ActionType.TYPE:
            await self._controller.type_text(str(arguments["text"]))
        elif action.action == ActionType.HOTKEY:
            await self._controller.hotkey(*[str(key) for key in arguments["keys"]])
        elif action.action == ActionType.SCROLL:
            await self._controller.scroll(int(arguments["clicks"]))
        elif action.action == ActionType.SCREENSHOT:
            screenshot = (await self._controller.screenshot()).hex()
            return self._recorder.record(
                action.action, arguments, "completed", screenshot
            )
        elif action.action == ActionType.BROWSER_OPEN:
            await self._controller.browser_open(str(arguments["url"]))
        elif action.action == ActionType.BROWSER_FILL:
            await self._controller.browser_fill(
                str(arguments["selector"]), str(arguments["value"])
            )
        elif action.action == ActionType.BROWSER_UPLOAD:
            await self._controller.browser_upload(
                str(arguments["selector"]),
                str(self._workspace_path(str(arguments["path"]))),
            )
        elif action.action == ActionType.BROWSER_DOWNLOAD:
            await self._controller.browser_download(
                str(arguments["selector"]),
                str(self._workspace_path(str(arguments["path"]))),
            )
        elif action.action == ActionType.BROWSER_WAIT:
            await self._controller.browser_wait(str(arguments["selector"]))
        elif action.action == ActionType.BROWSER_SCREENSHOT:
            screenshot = (await self._controller.browser_screenshot()).hex()
            return self._recorder.record(
                action.action, arguments, "completed", screenshot
            )
        elif action.action == ActionType.VSCODE_OPEN_FOLDER:
            await self._controller.hotkey("ctrl", "o")
            await self._controller.type_text(str(arguments["path"]))
            await self._controller.hotkey("enter")
        elif action.action == ActionType.VSCODE_SEARCH:
            await self._controller.hotkey("ctrl", "shift", "f")
            await self._controller.type_text(str(arguments["query"]))
        elif action.action == ActionType.VSCODE_EDIT:
            await self._controller.hotkey("ctrl", "p")
            await self._controller.type_text(str(arguments["file"]))
            await self._controller.hotkey("enter")
            await self._controller.type_text(str(arguments["text"]))
        elif action.action == ActionType.VSCODE_RUN_COMMAND:
            await self._controller.hotkey("ctrl", "shift", "p")
            await self._controller.type_text(str(arguments["command"]))
            await self._controller.hotkey("enter")
        elif action.action == ActionType.FILE_CREATE:
            target = self._workspace_path(str(arguments["path"]))
            target.parent.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(
                target.write_text, str(arguments.get("content", "")), "utf-8"
            )
        elif action.action == ActionType.FILE_RENAME:
            source, destination = self._workspace_path(
                str(arguments["source"])
            ), self._workspace_path(str(arguments["destination"]))
            await asyncio.to_thread(source.rename, destination)
        elif action.action == ActionType.FILE_COPY:
            source, destination = self._workspace_path(
                str(arguments["source"])
            ), self._workspace_path(str(arguments["destination"]))
            await asyncio.to_thread(shutil.copy2, source, destination)
        elif action.action == ActionType.FILE_MOVE:
            source, destination = self._workspace_path(
                str(arguments["source"])
            ), self._workspace_path(str(arguments["destination"]))
            await asyncio.to_thread(shutil.move, source, destination)
        elif action.action == ActionType.FILE_DELETE:
            target = self._workspace_path(str(arguments["path"]))
            await asyncio.to_thread(target.unlink)
        elif action.action == ActionType.FILE_COMPRESS:
            source, archive = self._workspace_path(
                str(arguments["source"])
            ), self._workspace_path(str(arguments["archive"]))
            archive.parent.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(self._compress, source, archive)
        elif action.action == ActionType.FILE_EXTRACT:
            archive, destination = self._workspace_path(
                str(arguments["archive"])
            ), self._workspace_path(str(arguments["destination"]))
            destination.mkdir(parents=True, exist_ok=True)
            await asyncio.to_thread(self._extract, archive, destination)
        else:
            raise ValueError(f"Unsupported computer action: {action.action}")
        return self._recorder.record(action.action, arguments, "completed")

    @staticmethod
    def _compress(source: Path, archive: Path) -> None:
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as target:
            if source.is_dir():
                for item in source.rglob("*"):
                    if item.is_file():
                        target.write(item, item.relative_to(source.parent))
            else:
                target.write(source, source.name)

    @staticmethod
    def _extract(archive: Path, destination: Path) -> None:
        with zipfile.ZipFile(archive) as source:
            for member in source.infolist():
                target = (destination / member.filename).resolve()
                if (
                    destination.resolve() not in target.parents
                    and target != destination.resolve()
                ):
                    raise PermissionError("Archive contains an unsafe path.")
            source.extractall(destination)

    async def execute_plan(
        self, actions: list[UIAction], goal: str, confirmed: bool
    ) -> list[dict[str, Any]]:
        """Execute ordered actions; stop immediately at the first error for safety."""
        results = []
        for action in actions:
            results.append(await self.execute(action, goal, confirmed))
        return results
