"""Translate high-level desktop goals into safe executable UI actions."""

from app.services.computer.state import ActionType, UIAction


class ComputerPlanner:
    """Produce an inspectable initial action sequence for common goals."""

    def plan(self, goal: str) -> list[UIAction]:
        """Create an intent-specific plan; visual agents may refine it after observation."""
        text = goal.lower()
        if "open" in text and "http" in text:
            url = next((word for word in goal.split() if word.startswith("http")), "")
            return [
                UIAction(
                    action=ActionType.BROWSER_OPEN,
                    arguments={"url": url},
                    description="Open requested web page.",
                )
            ]
        if "copy" in text:
            return [
                UIAction(
                    action=ActionType.HOTKEY,
                    arguments={"keys": ["ctrl", "c"]},
                    description="Copy selected content.",
                )
            ]
        return [
            UIAction(
                action=ActionType.SCREENSHOT,
                description="Observe the screen before taking further action.",
            )
        ]
