"""Screen capture and structured UI observation service."""

import base64
from dataclasses import dataclass

from app.services.computer.controller import ComputerController
from app.services.computer.ui_parser import UIParser


@dataclass(frozen=True)
class ScreenObservation:
    """Screenshot plus parsed UI tree for a desktop state."""

    image_base64: str
    ui_tree: dict


class ScreenObserver:
    """Capture the desktop and derive a structured UI representation."""

    def __init__(self, controller: ComputerController, parser: UIParser) -> None:
        self._controller = controller
        self._parser = parser

    async def observe(self) -> ScreenObservation:
        """Capture the primary monitor and parse visible UI components."""
        image = await self._controller.screenshot()
        return ScreenObservation(
            base64.b64encode(image).decode("ascii"), await self._parser.parse(image)
        )
