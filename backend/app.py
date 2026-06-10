"""Application entry point - orchestrates tray, webview, and uvicorn threads."""

import sys
import threading
import time

from backend.core.constants import DEFAULT_HOST, DEFAULT_PORT
from backend.core.logger import get_logger, setup_logging
from backend.infrastructure.shutdown import on_shutdown, request_shutdown, wait_for_shutdown

logger = get_logger("app")


def run_uvicorn(host: str, port: int) -> None:
    """Run uvicorn in a daemon thread."""
    import uvicorn

    config = uvicorn.Config(
        "backend.main:create_app",
        factory=True,
        host=host,
        port=port,
        log_level="warning",
    )
    server = uvicorn.Server(config)

    on_shutdown(server.should_exit.__bool__)

    server.run()


def main() -> None:
    """Application entry point."""
    setup_logging()
    logger.info("Starting Desktop Pet application")

    host = DEFAULT_HOST
    port = DEFAULT_PORT

    uvicorn_thread = threading.Thread(
        target=run_uvicorn,
        args=(host, port),
        daemon=True,
    )
    uvicorn_thread.start()

    time.sleep(1)

    url = f"http://{host}:{port}"

    try:
        from backend.infrastructure.webview_bridge import WebViewBridge
        from backend.infrastructure.tray import TrayManager

        webview_bridge = WebViewBridge(url)

        tray = TrayManager(
            on_show=webview_bridge.show,
            on_hide=webview_bridge.hide,
            on_quit=request_shutdown,
        )
        tray.start()

        on_shutdown(tray.stop)
        on_shutdown(webview_bridge.destroy)

        webview_bridge.start()

    except ImportError as e:
        logger.warning(f"GUI dependencies not available ({e}), running API-only mode")
        logger.info(f"API server running at {url}")
        try:
            wait_for_shutdown()
        except KeyboardInterrupt:
            request_shutdown()

    logger.info("Application exited")


if __name__ == "__main__":
    main()
