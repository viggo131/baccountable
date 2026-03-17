"""
notification_service.py — Native macOS desktop notifications every 2 hours.

Uses osascript (AppleScript) to fire system notifications — no extra
dependencies required on macOS.
"""

from __future__ import annotations

import subprocess
import threading
import time
from typing import Callable, Optional


NOTIFICATION_INTERVAL_SECONDS = 7200  # 2 hours


def _sanitize_for_applescript(text: str) -> str:
    """Strip characters that could break out of an AppleScript string literal."""
    import re
    return re.sub(r"[\"'\\]", "", text)


def _send_macos_notification(title: str, body: str) -> None:
    """Fire a native macOS notification via osascript."""
    title_safe = _sanitize_for_applescript(title)
    body_safe = _sanitize_for_applescript(body)
    script = (
        f'display notification "{body_safe}" '
        f'with title "{title_safe}" '
        f'sound name "Ping"'
    )
    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=False,
            timeout=5,
            capture_output=True,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass  # Silently ignore if not on macOS or osascript fails


class NotificationService:
    """
    Background daemon thread that fires a macOS notification every 2 hours
    while the app is running.
    """

    def __init__(self, get_status_fn: Callable[[], str]) -> None:
        """
        Args:
            get_status_fn: A callable (no args) that returns the current
                           task-status string, e.g. "3/5 tasks complete".
                           Called each time a notification fires.
        """
        self._get_status = get_status_fn
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Start the background notification loop."""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Signal the background thread to stop gracefully."""
        self._stop_event.set()

    def fire_now(self) -> None:
        """Immediately fire a notification (useful for testing)."""
        status = self._get_status()
        _send_macos_notification(
            title="🐾 Accountability Pet",
            body=f"Check in! {status}",
        )

    def _loop(self) -> None:
        """Wait 2 hours then fire a notification, until stopped."""
        while not self._stop_event.wait(timeout=NOTIFICATION_INTERVAL_SECONDS):
            try:
                status = self._get_status()
                _send_macos_notification(
                    title="🐾 Accountability Pet",
                    body=f"Bi-hourly check-in: {status}",
                )
            except Exception:
                pass  # Never crash the daemon thread
