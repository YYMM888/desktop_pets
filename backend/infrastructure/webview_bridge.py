"""pywebview window management bridge."""

import threading
from typing import Any

from backend.core.logger import get_logger

logger = get_logger("webview_bridge")


class WebViewBridge:
    """Manages the pywebview window and provides JS-callable API."""

    def __init__(self, url: str, title: str = "Desktop Pet") -> None:
        self._url = url
        self._title = title
        self._window = None
        self._ready_event = threading.Event()

    def start(self) -> None:
        """Start pywebview on the current thread (must be main thread on Windows)."""
        try:
            import webview

            self._window = webview.create_window(
                self._title,
                self._url,
                width=300,
                height=300,
                resizable=False,
                frameless=True,
                transparent=True,
                on_top=True,
                js_api=self,
            )
            webview.start(func=self._on_loaded, debug=False)
        except ImportError:
            logger.warning("pywebview not available, running in headless mode")
        except Exception as e:
            logger.error(f"WebView error: {e}")

    def _on_loaded(self) -> None:
        self._ready_event.set()

    def show(self) -> None:
        if self._window:
            self._window.show()

    def hide(self) -> None:
        if self._window:
            self._window.hide()

    def toggle_on_top(self, value: bool) -> None:
        if self._window:
            self._window.on_top = value

    def move(self, x: int, y: int) -> None:
        if self._window:
            self._window.move(x, y)

    def destroy(self) -> None:
        if self._window:
            self._window.destroy()

    # JS-callable API methods
    def get_position(self) -> dict[str, int]:
        """Called from JS to get window position."""
        if self._window:
            return {"x": self._window.x, "y": self._window.y}
        return {"x": 0, "y": 0}

    def set_position(self, x: int, y: int) -> None:
        """Called from JS to move the window."""
        self.move(x, y)
