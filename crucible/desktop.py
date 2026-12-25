"""Desktop entry point: the same server on a free localhost port, shown in a native window."""

import base64
import logging
import os
import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

import httpx
import uvicorn
import webview

from .app import app

log = logging.getLogger(__name__)

PROJECT_TYPES = ("Crucible project (*.crucible.json)", "JSON files (*.json)", "All files (*.*)")


class Server:
    """Uvicorn in a background thread."""

    def __init__(self) -> None:
        # Bind here and hand the socket over, so nothing else can take the port in between.
        self._socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._socket.bind(("127.0.0.1", 0))
        self.url = f"http://127.0.0.1:{self._socket.getsockname()[1]}"
        self._server = uvicorn.Server(
            uvicorn.Config(app, log_config=None, log_level="warning", timeout_graceful_shutdown=2)
        )
        self._thread = threading.Thread(
            target=self._server.run, kwargs={"sockets": [self._socket]}, daemon=True
        )

    def start(self, timeout: float = 30) -> None:
        self._thread.start()
        deadline = time.monotonic() + timeout
        with httpx.Client(trust_env=False, timeout=1) as client:
            while time.monotonic() < deadline and self._thread.is_alive():
                try:
                    if client.get(f"{self.url}/api/version").is_success:
                        return
                except httpx.TransportError:
                    pass
                time.sleep(0.02)
        raise RuntimeError("The Crucible server did not start.")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=5)


def write_file(path: Path, content: bytes) -> None:
    """Write next to the target and swap, so a failed save never damages the old file."""
    path = path.resolve()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".crucible-", delete=False) as tmp:
        try:
            tmp.write(content)
            tmp.close()
            if path.exists():
                os.chmod(tmp.name, path.stat().st_mode & 0o777)
            elif os.name == "posix":
                os.chmod(tmp.name, 0o644)
            os.replace(tmp.name, path)
        except BaseException:
            tmp.close()
            Path(tmp.name).unlink(missing_ok=True)
            raise


class Bridge:
    """What the page can call as `window.pywebview.api.*`.

    The page never sees or sends file paths. Attributes are private because pywebview
    exposes every public one.
    """

    def __init__(self) -> None:
        self._window: webview.Window | None = None
        self._path: Path | None = None    # the file Save writes to
        self._picked: Path | None = None  # opened, but not yet accepted by the page
        self._folder = ""                 # where the next dialog starts
        self._dirty = False

    def _dialog(self, kind, **options) -> Path | None:
        result = self._window.create_file_dialog(kind, directory=self._folder, **options)
        if not result:
            return None
        path = Path(result if isinstance(result, str) else result[0])
        self._folder = str(path.parent)
        return path

    def open_project(self) -> str | None:
        """Ask for a file and return its text, or None if cancelled."""
        path = self._dialog(webview.FileDialog.OPEN, file_types=PROJECT_TYPES)
        if path is None:
            return None
        try:
            text = path.read_bytes().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError(f"{path.name} is not a text file") from None
        self._picked = path
        return text

    def accept_project(self) -> None:
        """The opened file was valid: Save now writes back to it."""
        self._path = self._picked

    def forget_file(self) -> None:
        self._path = None

    def save_project(self, text: str, filename: str, ask: bool) -> bool:
        """Save to the current file, asking for one if there is none or `ask` is set."""
        path = self._path
        if ask or path is None:
            path = self._dialog(
                webview.FileDialog.SAVE,
                save_filename=path.name if path else filename,
                file_types=PROJECT_TYPES,
            )
            if path is None:
                return False
        write_file(path, text.encode("utf-8"))
        self._path = path
        return True

    def save_file(self, filename: str, data: str) -> bool:
        path = self._dialog(webview.FileDialog.SAVE, save_filename=filename)
        if path is None:
            return False
        write_file(path, base64.b64decode(data))
        return True

    def set_dirty(self, dirty: bool) -> None:
        self._dirty = bool(dirty)

    def quit(self) -> None:
        self._dirty = False
        self._window.destroy()

    def _on_closing(self) -> bool:
        if not self._dirty:
            return True
        # This runs on the GUI thread, which the page needs in order to answer. So keep the
        # window open and let the page ask; it calls quit() on confirmation.
        threading.Thread(target=self._confirm_close, daemon=True).start()
        return False

    def _confirm_close(self) -> None:
        self._window.evaluate_js("window.crucibleConfirmClose()")


def allow_copying(window) -> None:
    """Let the page's Copy button work under Qt, which blocks copying by default.

    This covers `execCommand("copy")` only, so that is what platform.js uses here. The newer
    clipboard API makes Qt ask pywebview for permission, and that handler crashes on PyQt6.
    """
    if webview.renderer != "qtwebengine":
        return
    from qtpy.QtWebEngineCore import QWebEngineSettings

    settings = window.native.webview.settings()
    settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanAccessClipboard, True)


def main() -> None:
    server = Server()
    server.start()
    try:
        bridge = Bridge()
        window = webview.create_window(
            "Crucible",
            f"{server.url}/?desktop",
            js_api=bridge,
            width=1400,
            height=900,
            min_size=(960, 640),
            background_color="#0a0a0a",
        )
        bridge._window = window
        window.events.closing += bridge._on_closing
        window.events.before_show += allow_copying
        # On Linux prefer Qt; pywebview still falls back to GTK, and PYWEBVIEW_GUI overrides.
        prefer_qt = sys.platform.startswith("linux") and "PYWEBVIEW_GUI" not in os.environ
        webview.start(gui="qt" if prefer_qt else None)
    except webview.errors.WebViewException as exc:
        sys.exit(f"Could not open a window: {exc}\nOn Linux, install the Qt extra: pip install -e '.[qt]'")
    finally:
        server.stop()


if __name__ == "__main__":
    main()
