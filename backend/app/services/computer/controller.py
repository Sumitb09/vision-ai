"""Desktop and browser interaction adapters with lazy optional dependencies."""

import asyncio
import io
from functools import partial
from typing import Any, Protocol

from PIL import Image

from app.core.config import settings


class DesktopBackend(Protocol):
    """Subset of PyAutoGUI used by the controller and replaceable in tests."""

    def position(self) -> Any: ...
    def moveTo(self, x: int, y: int, duration: float = 0) -> None: ...
    def click(
        self,
        x: int | None = None,
        y: int | None = None,
        clicks: int = 1,
        button: str = "left",
    ) -> None: ...
    def dragTo(
        self, x: int, y: int, duration: float = 0, button: str = "left"
    ) -> None: ...
    def write(self, text: str, interval: float = 0) -> None: ...
    def hotkey(self, *keys: str) -> None: ...
    def scroll(self, clicks: int) -> None: ...
    def screenshot(self) -> Image.Image: ...


class ComputerController:
    """Execute mouse, keyboard, screenshot, and Playwright browser operations."""

    def __init__(self, backend: DesktopBackend | None = None) -> None:
        self._backend = backend
        self._playwright: Any | None = None
        self._browser: Any | None = None
        self._page: Any | None = None

    def _desktop(self) -> DesktopBackend:
        if self._backend is None:
            try:
                import pyautogui
            except ImportError as exc:
                raise RuntimeError(
                    "pyautogui is required for desktop automation."
                ) from exc
            pyautogui.PAUSE = 0.05
            self._backend = pyautogui
        return self._backend

    async def move(self, x: int, y: int, duration: float = 0.2) -> None:
        """Move the pointer with a bounded speed."""
        await asyncio.to_thread(
            self._desktop().moveTo, x, y, min(duration, settings.max_mouse_speed)
        )

    async def click(
        self, x: int, y: int, clicks: int = 1, button: str = "left"
    ) -> None:
        """Click at screen coordinates."""
        await asyncio.to_thread(
            partial(self._desktop().click, x, y, clicks=clicks, button=button)
        )

    async def drag(self, x: int, y: int, duration: float = 0.3) -> None:
        """Drag from current pointer location to the target coordinate."""
        await asyncio.to_thread(
            partial(
                self._desktop().dragTo,
                x,
                y,
                duration=min(duration, settings.max_mouse_speed),
                button="left",
            )
        )

    async def type_text(self, text: str) -> None:
        """Type text through the active desktop application."""
        await asyncio.to_thread(self._desktop().write, text, 0.01)

    async def hotkey(self, *keys: str) -> None:
        """Press a keyboard shortcut such as Ctrl+L or Cmd+Space."""
        await asyncio.to_thread(self._desktop().hotkey, *keys)

    async def scroll(self, clicks: int) -> None:
        """Scroll the active desktop surface."""
        await asyncio.to_thread(self._desktop().scroll, clicks)

    async def screenshot(self) -> bytes:
        """Capture the primary display and return PNG bytes."""
        image = await asyncio.to_thread(self._desktop().screenshot)
        output = io.BytesIO()
        image.save(output, format="PNG")
        return output.getvalue()

    async def browser_open(self, url: str) -> None:
        """Open a page in a managed Playwright Chromium browser."""
        if self._page is None:
            try:
                from playwright.async_api import async_playwright
            except ImportError as exc:
                raise RuntimeError(
                    "playwright is required for browser automation."
                ) from exc
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(headless=False)
            self._page = await self._browser.new_page()
            self._page.set_default_timeout(settings.playwright_timeout)
        await self._page.goto(url, wait_until="domcontentloaded")

    async def browser_fill(self, selector: str, value: str) -> None:
        """Fill a browser form control using a Playwright selector."""
        if self._page is None:
            raise RuntimeError("Open a browser page before filling a form.")
        await self._page.fill(selector, value)

    async def browser_upload(self, selector: str, path: str) -> None:
        """Upload a file to a browser file input."""
        if self._page is None:
            raise RuntimeError("Open a browser page before uploading a file.")
        await self._page.set_input_files(selector, path)

    async def browser_download(self, selector: str, path: str) -> None:
        """Click a download control and save the resulting file at a caller-approved path."""
        if self._page is None:
            raise RuntimeError("Open a browser page before downloading a file.")
        async with self._page.expect_download() as download_info:
            await self._page.click(selector)
        await (await download_info.value).save_as(path)

    async def browser_wait(self, selector: str) -> None:
        """Wait until a browser element becomes visible."""
        if self._page is None:
            raise RuntimeError("Open a browser page before waiting for a selector.")
        await self._page.locator(selector).wait_for(state="visible")

    async def browser_screenshot(self) -> bytes:
        """Capture the active browser page as PNG bytes."""
        if self._page is None:
            raise RuntimeError("Open a browser page before taking a screenshot.")
        return await self._page.screenshot(full_page=True)

    async def close(self) -> None:
        """Close owned browser resources."""
        if self._browser is not None:
            await self._browser.close()
        if self._playwright is not None:
            await self._playwright.stop()
