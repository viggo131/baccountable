"""
transition_screen.py — 60-second visual countdown pushing user into the next task.
"""

from __future__ import annotations
import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_VOID       = "#080808"
BG_CARD       = "#0f0f0f"
BORDER        = "#1e1e1e"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
GREEN         = "#3dd68c"
GREEN_DARK    = "#0d2a18"


class TransitionScreen(ctk.CTkToplevel):
    """
    Overlay shown when a task is completed, enforcing a countdown
    to prevent distraction before the next task begins.
    """

    def __init__(self, parent: ctk.CTk, next_task_title: str, duration: int = 60) -> None:
        super().__init__(parent)
        self._next_task_title = next_task_title
        self._time_left = duration

        self.title("MOMENTUM")
        self.geometry("700x440")
        self.resizable(False, False)

        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._dismiss)
        self.bind("<Escape>", lambda _e: self._dismiss())
        self.attributes("-topmost", True)

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_VOID)

        # Green top rule — success state
        ctk.CTkFrame(self, fg_color=GREEN, height=3, corner_radius=0).pack(fill="x")

        ctk.CTkLabel(
            self,
            text="TASK  COMPLETE",
            font=("Courier", 26, "bold"),
            text_color=GREEN,
        ).pack(pady=(40, 4))

        ctk.CTkLabel(
            self,
            text="keep the momentum going",
            font=("Menlo", 11),
            text_color=TEXT_DIM,
        ).pack()

        # Big timer — amber monospace
        self._timer_label = ctk.CTkLabel(
            self,
            text=str(self._time_left),
            font=("Menlo", 80, "bold"),
            text_color=AMBER,
        )
        self._timer_label.pack(pady=(14, 10))

        # Next task card
        next_wrapper = ctk.CTkFrame(self, fg_color="transparent")
        next_wrapper.pack(fill="x", padx=110, pady=(8, 16))

        ctk.CTkFrame(
            next_wrapper,
            fg_color=AMBER,
            width=3,
            corner_radius=0,
        ).pack(side="left", fill="y")

        next_card = ctk.CTkFrame(next_wrapper, fg_color=BG_CARD, corner_radius=0)
        next_card.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            next_card,
            text="NEXT  SCHEDULED  BLOCK",
            font=("Courier", 9, "bold"),
            text_color=TEXT_DIM,
        ).pack(pady=(12, 4))

        ctk.CTkLabel(
            next_card,
            text=self._next_task_title,
            font=("Courier", 17, "bold"),
            text_color=TEXT_WARM,
        ).pack(pady=(0, 12))

        # Start now button
        ctk.CTkButton(
            self,
            text="START  NOW",
            command=self._dismiss,
            height=40,
            width=200,
            font=("Courier", 13, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#080808",
            corner_radius=0,
        ).pack(pady=8)

        self._tick()

    def _tick(self) -> None:
        if self._time_left > 0:
            self._timer_label.configure(text=str(self._time_left))
            self._time_left -= 1
            self.after(1000, self._tick)
        else:
            self._dismiss()

    def _dismiss(self) -> None:
        self.destroy()
