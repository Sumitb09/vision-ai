"""Safety policy for computer-use actions."""

from app.core.config import settings
from app.services.computer.state import ActionType, UIAction


class ComputerPermissionError(PermissionError):
    """Raised when an action requires missing confirmation or is denied by policy."""


class ComputerPermissionPolicy:
    """Require explicit consent for externally impactful desktop actions."""

    _DESTRUCTIVE = {ActionType.FILE_DELETE}
    _CONFIRMATION_KEYWORDS = (
        "payment",
        "purchase",
        "checkout",
        "send email",
        "shutdown",
        "format",
        "system settings",
    )

    def authorize(self, action: UIAction, goal: str, confirmed: bool) -> None:
        """Reject destructive or sensitive operations unless policy and consent allow them."""
        sensitive_goal = any(
            keyword in goal.lower() for keyword in self._CONFIRMATION_KEYWORDS
        )
        requires_confirmation = action.action in self._DESTRUCTIVE or sensitive_goal
        if requires_confirmation and not confirmed:
            raise ComputerPermissionError(
                "This action requires explicit user confirmation."
            )
        if (
            action.action in self._DESTRUCTIVE
            and not settings.allow_destructive_actions
        ):
            raise ComputerPermissionError(
                "Destructive computer actions are disabled by policy."
            )
