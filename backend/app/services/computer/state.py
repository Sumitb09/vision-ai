"""Computer-use state and action domain models."""

from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class ActionType(StrEnum):
    MOVE = "move"
    CLICK = "click"
    DOUBLE_CLICK = "double_click"
    RIGHT_CLICK = "right_click"
    DRAG = "drag"
    TYPE = "type"
    HOTKEY = "hotkey"
    SCROLL = "scroll"
    SCREENSHOT = "screenshot"
    BROWSER_OPEN = "browser_open"
    BROWSER_FILL = "browser_fill"
    BROWSER_UPLOAD = "browser_upload"
    BROWSER_DOWNLOAD = "browser_download"
    BROWSER_WAIT = "browser_wait"
    BROWSER_SCREENSHOT = "browser_screenshot"
    VSCODE_OPEN_FOLDER = "vscode_open_folder"
    VSCODE_SEARCH = "vscode_search"
    VSCODE_EDIT = "vscode_edit"
    VSCODE_RUN_COMMAND = "vscode_run_command"
    FILE_CREATE = "file_create"
    FILE_RENAME = "file_rename"
    FILE_DELETE = "file_delete"
    FILE_COPY = "file_copy"
    FILE_MOVE = "file_move"
    FILE_COMPRESS = "file_compress"
    FILE_EXTRACT = "file_extract"


class UIAction(BaseModel):
    """An executable computer interaction action."""

    action: ActionType
    arguments: dict[str, Any] = Field(default_factory=dict)
    description: str = ""


class ComputerState(BaseModel):
    """Observable current desktop state."""

    cursor_x: int = 0
    cursor_y: int = 0
    focused_window: str | None = None
    active_task: str | None = None
    clipboard: str | None = None


class ComputerRequest(BaseModel):
    """Computer-use execution request."""

    goal: str = Field(min_length=1, max_length=10_000)
    actions: list[UIAction] = Field(default_factory=list)
    confirmed: bool = False


class ComputerResult(BaseModel):
    """Result for an action or complete computer-use task."""

    task_id: str
    state: ComputerState
    actions: list[dict[str, Any]]
