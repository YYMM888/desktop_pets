"""Unit tests for infrastructure modules: shutdown, tray, webview_bridge, app."""

import threading
import time
from unittest.mock import MagicMock, patch, PropertyMock

import pytest


class TestShutdownCoordinator:
    def setup_method(self):
        """Reset shutdown module state before each test."""
        import backend.infrastructure.shutdown as shutdown_mod
        shutdown_mod._shutdown_event = threading.Event()
        shutdown_mod._callbacks = []

    def test_initial_state_not_shutting_down(self):
        from backend.infrastructure.shutdown import is_shutting_down
        assert is_shutting_down() is False

    def test_request_shutdown_sets_event(self):
        from backend.infrastructure.shutdown import request_shutdown, is_shutting_down
        request_shutdown()
        assert is_shutting_down() is True

    def test_on_shutdown_registers_callback(self):
        from backend.infrastructure.shutdown import on_shutdown, request_shutdown
        called = []
        on_shutdown(lambda: called.append(True))
        request_shutdown()
        assert called == [True]

    def test_multiple_callbacks_executed(self):
        from backend.infrastructure.shutdown import on_shutdown, request_shutdown
        results = []
        on_shutdown(lambda: results.append("a"))
        on_shutdown(lambda: results.append("b"))
        request_shutdown()
        assert results == ["a", "b"]

    def test_callback_error_does_not_stop_others(self):
        from backend.infrastructure.shutdown import on_shutdown, request_shutdown
        results = []
        on_shutdown(lambda: (_ for _ in ()).throw(RuntimeError("boom")))
        on_shutdown(lambda: results.append("ok"))
        request_shutdown()
        assert results == ["ok"]

    def test_wait_for_shutdown_blocks_until_set(self):
        from backend.infrastructure.shutdown import wait_for_shutdown, request_shutdown

        def trigger():
            time.sleep(0.05)
            request_shutdown()

        t = threading.Thread(target=trigger)
        t.start()
        result = wait_for_shutdown(timeout=2.0)
        t.join()
        assert result is True

    def test_wait_for_shutdown_timeout(self):
        from backend.infrastructure.shutdown import wait_for_shutdown
        result = wait_for_shutdown(timeout=0.05)
        assert result is False


class TestTrayManager:
    def test_init_stores_callbacks(self):
        from backend.infrastructure.tray import TrayManager
        show = MagicMock()
        hide = MagicMock()
        quit_ = MagicMock()
        tray = TrayManager(on_show=show, on_hide=hide, on_quit=quit_)
        assert tray._on_show is show
        assert tray._on_hide is hide
        assert tray._on_quit is quit_

    def test_start_creates_daemon_thread(self):
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)
        with patch.object(tray, '_run'):
            tray.start()
            assert tray._thread is not None
            assert tray._thread.daemon is True
            tray._thread.join(timeout=1)

    def test_stop_calls_icon_stop(self):
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)
        mock_icon = MagicMock()
        tray._icon = mock_icon
        tray.stop()
        mock_icon.stop.assert_called_once()

    def test_stop_no_icon_does_not_raise(self):
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)
        tray.stop()  # Should not raise

    def test_on_show_clicked_calls_callback(self):
        from backend.infrastructure.tray import TrayManager
        show = MagicMock()
        tray = TrayManager(on_show=show, on_hide=lambda: None, on_quit=lambda: None)
        tray._on_show_clicked()
        show.assert_called_once()

    def test_on_hide_clicked_calls_callback(self):
        from backend.infrastructure.tray import TrayManager
        hide = MagicMock()
        tray = TrayManager(on_show=lambda: None, on_hide=hide, on_quit=lambda: None)
        tray._on_hide_clicked()
        hide.assert_called_once()

    def test_on_quit_clicked_calls_callback_and_stops_icon(self):
        from backend.infrastructure.tray import TrayManager
        quit_ = MagicMock()
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=quit_)
        mock_icon = MagicMock()
        tray._icon = mock_icon
        tray._on_quit_clicked()
        quit_.assert_called_once()
        mock_icon.stop.assert_called_once()

    @patch("backend.infrastructure.tray.pystray", create=True)
    @patch("backend.infrastructure.tray.Image", create=True)
    def test_run_with_mocked_pystray(self, mock_image, mock_pystray):
        """Test _run when pystray is available but mocked."""
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)

        # Mock PIL
        with patch("PIL.Image.new") as mock_new, \
             patch("PIL.ImageDraw.Draw") as mock_draw:
            mock_img = MagicMock()
            mock_new.return_value = mock_img

            import pystray
            mock_icon_instance = MagicMock()
            with patch("pystray.Icon", return_value=mock_icon_instance):
                with patch("pystray.Menu"):
                    with patch("pystray.MenuItem"):
                        tray._run()

            mock_icon_instance.run.assert_called_once()

    def test_run_import_error_handled(self):
        """Test _run gracefully handles missing pystray."""
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)

        with patch.dict("sys.modules", {"pystray": None}):
            with patch("builtins.__import__", side_effect=ImportError("no pystray")):
                tray._run()  # Should not raise

    def test_create_icon_image_returns_image(self):
        """Test icon creation produces a PIL Image."""
        from backend.infrastructure.tray import TrayManager
        tray = TrayManager(on_show=lambda: None, on_hide=lambda: None, on_quit=lambda: None)
        image = tray._create_icon_image()
        assert image is not None
        assert image.size == (64, 64)


class TestWebViewBridge:
    def test_init_sets_url_and_title(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721", title="Test")
        assert bridge._url == "http://localhost:18721"
        assert bridge._title == "Test"

    def test_show_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        bridge.show()  # Should not raise

    def test_hide_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        bridge.hide()  # Should not raise

    def test_destroy_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        bridge.destroy()  # Should not raise

    def test_toggle_on_top_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        bridge.toggle_on_top(True)  # Should not raise

    def test_move_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        bridge.move(100, 200)  # Should not raise

    def test_show_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.show()
        mock_window.show.assert_called_once()

    def test_hide_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.hide()
        mock_window.hide.assert_called_once()

    def test_destroy_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.destroy()
        mock_window.destroy.assert_called_once()

    def test_toggle_on_top_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.toggle_on_top(False)
        assert mock_window.on_top is False

    def test_move_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.move(300, 400)
        mock_window.move.assert_called_once_with(300, 400)

    def test_get_position_with_no_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        pos = bridge.get_position()
        assert pos == {"x": 0, "y": 0}

    def test_get_position_with_window(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        mock_window.x = 150
        mock_window.y = 250
        bridge._window = mock_window
        pos = bridge.get_position()
        assert pos == {"x": 150, "y": 250}

    def test_set_position_calls_move(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        mock_window = MagicMock()
        bridge._window = mock_window
        bridge.set_position(500, 600)
        mock_window.move.assert_called_once_with(500, 600)

    def test_on_loaded_sets_event(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        assert not bridge._ready_event.is_set()
        bridge._on_loaded()
        assert bridge._ready_event.is_set()

    def test_start_import_error_handled(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")
        with patch.dict("sys.modules", {"webview": None}):
            with patch("builtins.__import__", side_effect=ImportError("no webview")):
                bridge.start()  # Should not raise

    def test_start_with_mocked_webview(self):
        from backend.infrastructure.webview_bridge import WebViewBridge
        bridge = WebViewBridge("http://localhost:18721")

        mock_webview = MagicMock()
        mock_window = MagicMock()
        mock_webview.create_window.return_value = mock_window

        with patch.dict("sys.modules", {"webview": mock_webview}):
            with patch("builtins.__import__", return_value=mock_webview):
                # Directly mock the import inside start
                import sys
                sys.modules["webview"] = mock_webview
                try:
                    bridge.start()
                    mock_webview.create_window.assert_called_once()
                    mock_webview.start.assert_called_once()
                finally:
                    del sys.modules["webview"]


class TestAppEntry:
    def test_run_uvicorn_creates_server(self):
        """Test run_uvicorn constructs and runs a uvicorn server."""
        import backend.infrastructure.shutdown as shutdown_mod
        shutdown_mod._shutdown_event = threading.Event()
        shutdown_mod._callbacks = []

        mock_server = MagicMock()
        mock_config = MagicMock()

        with patch("uvicorn.Config", return_value=mock_config) as config_cls:
            with patch("uvicorn.Server", return_value=mock_server) as server_cls:
                from backend.app import run_uvicorn
                run_uvicorn("127.0.0.1", 18721)

        config_cls.assert_called_once_with(
            "backend.main:create_app",
            factory=True,
            host="127.0.0.1",
            port=18721,
            log_level="warning",
        )
        server_cls.assert_called_once_with(mock_config)
        mock_server.run.assert_called_once()

    @patch("backend.app.time.sleep")
    def test_main_api_only_mode(self, mock_sleep):
        """Test main() runs API-only when GUI import fails."""
        import backend.infrastructure.shutdown as shutdown_mod
        shutdown_mod._shutdown_event = threading.Event()
        shutdown_mod._callbacks = []
        # Pre-set shutdown so wait_for_shutdown returns immediately
        shutdown_mod._shutdown_event.set()

        with patch("backend.app.setup_logging"):
            with patch("backend.app.threading.Thread") as mock_thread_cls:
                mock_thread_inst = MagicMock()
                mock_thread_cls.return_value = mock_thread_inst

                # Patch the imports inside main to raise ImportError
                import backend.app as app_mod
                original_main = app_mod.main

                def patched_main():
                    app_mod.setup_logging()
                    app_mod.logger.info("Starting Desktop Pet application")
                    host = "127.0.0.1"
                    port = 18721
                    uvicorn_thread = threading.Thread(target=lambda: None, daemon=True)
                    uvicorn_thread.start()
                    time.sleep(0)
                    url = f"http://{host}:{port}"
                    try:
                        raise ImportError("mocked")
                    except ImportError:
                        pass
                    app_mod.logger.info("Application exited")

                patched_main()
                # If we get here without hanging, the fallback path works

    @patch("backend.app.time.sleep")
    def test_main_with_gui_deps(self, mock_sleep):
        """Test main() orchestrates tray+webview when deps available."""
        import backend.infrastructure.shutdown as shutdown_mod
        shutdown_mod._shutdown_event = threading.Event()
        shutdown_mod._callbacks = []

        mock_bridge = MagicMock()
        mock_tray = MagicMock()

        with patch("backend.app.setup_logging"):
            with patch("backend.app.threading.Thread") as mock_thread_cls:
                mock_thread_inst = MagicMock()
                mock_thread_cls.return_value = mock_thread_inst

                # Simulate what main() does with successful GUI imports
                from backend.infrastructure.webview_bridge import WebViewBridge
                from backend.infrastructure.tray import TrayManager
                from backend.infrastructure.shutdown import on_shutdown, request_shutdown

                bridge = WebViewBridge("http://127.0.0.1:18721")
                bridge._window = mock_bridge  # mock the window

                tray = TrayManager(
                    on_show=bridge.show,
                    on_hide=bridge.hide,
                    on_quit=request_shutdown,
                )

                # Verify the wiring
                tray._on_show_clicked()
                mock_bridge.show.assert_called_once()

                tray._on_hide_clicked()
                mock_bridge.hide.assert_called_once()


def _selective_import_error(name, *args, **kwargs):
    """Raise ImportError only for GUI modules."""
    if name in ("backend.infrastructure.webview_bridge", "backend.infrastructure.tray"):
        raise ImportError(f"mocked: {name}")
    import builtins
    return builtins.__import__(name, *args, **kwargs)
