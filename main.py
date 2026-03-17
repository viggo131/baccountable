"""
main.py — Entry point for Accountability Pet.

Launch sequence:
  1. If setup_complete == False → show onboarding (API key input)
  2. If morning_answered == False → fetch AI questions → show morning screen
  3. Show main window (creature + timetable + stats)
  4. Start bi-hourly notification daemon
"""

from __future__ import annotations

import sys
import threading
import customtkinter as ctk

# ──────────────────────────────────────────────
# Appearance
# ──────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class App(ctk.CTk):
    """Root application window."""

    WIDTH = 1180
    HEIGHT = 760

    def __init__(self) -> None:
        super().__init__()

        self.title("🐾  Accountability Pet")
        self.geometry(f"{self.WIDTH}x{self.HEIGHT}")
        self.minsize(980, 640)
        self.configure(fg_color="#080808")

        # ── Data layer ──────────────────────────────
        from src.data_manager import DataManager
        self._dm = DataManager()

        # ── Main screen (built first, hidden behind gates) ──
        from src.ui.main_screen import MainScreen
        self._main = MainScreen(self, self._dm)
        self._main.pack(fill="both", expand=True)

        # ── Start notification daemon ───────────────
        self._start_notifications()

        # ── Run launch sequence after window is visible ──
        self.after(200, self._launch_sequence)

    # ------------------------------------------------------------------
    # Launch sequence
    # ------------------------------------------------------------------

    def _launch_sequence(self) -> None:
        if not self._dm.setup_complete:
            self._show_onboarding()
        elif not self._dm.morning_answered:
            self._load_and_show_morning()
        # else: all gates passed → main screen is already shown

    def _show_onboarding(self) -> None:
        from src.ui.onboarding_screen import OnboardingScreen

        def on_complete(api_key: str) -> None:
            self._dm.api_key = api_key
            self._dm.setup_complete = True
            self._dm.save()
            self._load_and_show_morning()

        OnboardingScreen(self, on_complete=on_complete)

    def _load_and_show_morning(self) -> None:
        """Fetch AI questions in a background thread, then show morning screen."""
        def fetch() -> None:
            from src.openai_service import generate_morning_questions
            history = self._dm.get_weekly_stats()
            last = history[0] if history else None
            summary = (
                {
                    "completed": last["completed"],
                    "total": last["total_tasks"],
                    "creature_health": last["creature_health"],
                }
                if last
                else None
            )
            questions = generate_morning_questions(self._dm.api_key, summary)
            self.after(0, lambda: self._show_morning(questions))

        threading.Thread(target=fetch, daemon=True).start()

    def _show_morning(self, questions: list[str]) -> None:
        from src.ui.morning_screen import MorningScreen

        def on_complete(answers: list[str]) -> None:
            self._dm.morning_answered = True
            self._dm.save()
            self._main.refresh_all()
            # Kick off AI task extraction in background (only if key available)
            if self._dm.api_key:
                threading.Thread(
                    target=self._analyse_and_add_task,
                    args=(answers,),
                    daemon=True,
                ).start()

        MorningScreen(
            self,
            questions=questions,
            on_complete=on_complete,
            data_manager=self._dm,
        )

    def _analyse_and_add_task(self, answers: list[str]) -> None:
        """Background: extract primary task from morning ritual; show dialog if complex."""
        try:
            from src.morning_task_service import analyse_morning_ritual
            q1 = answers[0] if len(answers) > 0 else ""
            q2 = answers[1] if len(answers) > 1 else ""
            result = analyse_morning_ritual(self._dm.api_key, q1, q2)
            self.after(0, lambda: self._apply_morning_task(result))
        except Exception:
            pass  # Never crash the app in background threads

    def _apply_morning_task(self, result: dict) -> None:
        """Main thread: add task(s) or show breakdown dialog."""
        task_title = result.get("task_title", "")
        too_complex = result.get("too_complex", False)
        subtasks = result.get("subtasks", [])

        if too_complex and subtasks:
            from src.ui.morning_screen import TaskBreakdownDialog

            def keep() -> None:
                self._add_single_task(task_title)

            def breakdown() -> None:
                for st in subtasks:
                    self._add_single_task(st)

            TaskBreakdownDialog(
                self,
                task_title=task_title,
                subtasks=subtasks,
                on_keep=keep,
                on_breakdown=breakdown,
            )
        elif task_title:
            self._add_single_task(task_title)

    def _add_single_task(self, title: str) -> None:
        """Add a placeholder task for today and refresh the UI."""
        from datetime import datetime
        now = datetime.now()
        start = now.strftime("%H:%M")
        # Default to a 1-hour block from now
        end_hour = (now.hour + 1) % 24
        end = f"{end_hour:02d}:{now.minute:02d}"
        self._dm.add_task(title, start, end)
        self._dm.save()
        self._main.refresh_all()

    # ------------------------------------------------------------------
    # Notifications
    # ------------------------------------------------------------------

    def _start_notifications(self) -> None:
        from src.notification_service import NotificationService

        def get_status() -> str:
            tasks = self._dm.get_today_tasks()
            total = len(tasks)
            done = sum(1 for t in tasks if t["status"] == "completed")
            active = self._dm.get_active_task()
            if active:
                return f"Active now: {active.get('title', 'Focus block')} ({done}/{total} done today)"
            return f"{done}/{total} tasks complete today."

        self._notifier = NotificationService(get_status_fn=get_status)
        self._notifier.start()

    def on_close(self) -> None:
        self._notifier.stop()
        self.destroy()


# ──────────────────────────────────────────────
# Bootstrap
# ──────────────────────────────────────────────

def main() -> None:
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_close)
    app.mainloop()


if __name__ == "__main__":
    main()
