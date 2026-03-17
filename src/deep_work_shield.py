"""
deep_work_shield.py — Draft-only distraction monitor for macOS.

Review status:
  - Drafted but NOT integrated into main app loop.
  - Run manually for review before wiring into production flow.
"""

from __future__ import annotations

import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
from src.data_manager import DataManager


DISTRACTION_THRESHOLD_SECONDS = 15


def get_active_app_and_title() -> tuple[str, str]:
    """Return (frontmost app name, first window title) on macOS."""
    try:
        app_script = (
            'tell application "System Events" to get name of first application process '
            "whose frontmost is true"
        )
        app_name = subprocess.check_output(
            ["osascript", "-e", app_script],
            stderr=subprocess.DEVNULL,
        ).decode("utf-8").strip()

        window_script = f"""
        tell application "System Events"
            tell process "{app_name}"
                if exists (1st window) then
                    return name of 1st window
                end if
            end tell
        end tell
        """
        window_title = subprocess.check_output(
            ["osascript", "-e", window_script],
            stderr=subprocess.DEVNULL,
        ).decode("utf-8").strip()
        return app_name, window_title
    except Exception:
        return "", ""


def monitor_deep_work() -> None:
    dm = DataManager()
    distraction_time = 0

    print("Deep Work Shield draft is running.")
    print("This script is review-only and not integrated into the app startup.")

    while True:
        dm.load()
        active_task = dm.get_active_task(datetime.now())
        if not active_task:
            distraction_time = 0
            time.sleep(1)
            continue

        app, title = get_active_app_and_title()
        text = f"{app} {title}".lower()
        is_distracted = any(keyword in text for keyword in dm.distraction_keywords)

        if is_distracted:
            distraction_time += 1
            print(
                f"[{datetime.now().strftime('%H:%M:%S')}] distraction {distraction_time}s "
                f"during task '{active_task.get('title', 'Focus')}'"
            )
            if distraction_time >= DISTRACTION_THRESHOLD_SECONDS:
                dm.deplete_health(dm.distraction_hp_deduction)
                dm.save()
                print(
                    f"HP penalty applied (-{dm.distraction_hp_deduction}). "
                    "Timer reset for next detection window."
                )
                distraction_time = 0
        else:
            distraction_time = 0

        time.sleep(1)


if __name__ == "__main__":
    monitor_deep_work()
