"""System tray integration using pystray."""

import threading
from typing import Callable

from backend.core.logger import get_logger

logger = get_logger("tray")


class TrayManager:
    """Manages the system tray icon and menu."""

    def __init__(
        self,
        on_show: Callable[[], None],
        on_hide: Callable[[], None],
        on_quit: Callable[[], None],
    ) -> None:
        self._on_show = on_show
        self._on_hide = on_hide
        self._on_quit = on_quit
        self._icon = None
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        """Start the tray icon in a background thread."""
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the tray icon."""
        if self._icon:
            self._icon.stop()

    def _run(self) -> None:
        try:
            import pystray
            from PIL import Image

            image = self._create_icon_image()

            menu = pystray.Menu(
                pystray.MenuItem("Show Pet", self._on_show_clicked),
                pystray.MenuItem("Hide Pet", self._on_hide_clicked),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Quit", self._on_quit_clicked),
            )

            self._icon = pystray.Icon("DesktopPet", image, "Desktop Pet", menu)
            self._icon.run()
        except ImportError:
            logger.warning("pystray or PIL not available, tray disabled")
        except Exception as e:
            logger.error(f"Tray error: {e}")

    def _create_icon_image(self):
        """Create a simple icon image."""
        from PIL import Image, ImageDraw

        size = 64
        image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse([8, 8, size - 8, size - 8], fill=(100, 200, 100, 255))
        draw.ellipse([20, 20, 30, 30], fill=(50, 50, 50, 255))
        draw.ellipse([34, 20, 44, 30], fill=(50, 50, 50, 255))
        draw.arc([22, 35, 42, 48], start=0, end=180, fill=(50, 50, 50, 255), width=2)
        return image

    def _on_show_clicked(self, icon=None, item=None) -> None:
        self._on_show()

    def _on_hide_clicked(self, icon=None, item=None) -> None:
        self._on_hide()

    def _on_quit_clicked(self, icon=None, item=None) -> None:
        self._on_quit()
        if self._icon:
            self._icon.stop()
