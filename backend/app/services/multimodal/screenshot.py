"""Screenshot-specific Vision Language Model orchestration."""

from app.services.multimodal.prompts import SCREENSHOT_EXPLANATION
from app.services.multimodal.provider import ProviderResult, VisionProvider


class ScreenshotService:
    """Explain desktop, terminal, browser, editor, and messaging screenshots."""

    def __init__(self, provider: VisionProvider) -> None:
        self._provider = provider

    def analyze(self, image: bytes) -> ProviderResult:
        """Request a detailed screenshot explanation from the configured provider."""
        return self._provider.analyze(image, SCREENSHOT_EXPLANATION)
