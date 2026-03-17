"""
penalty_screen.py — Full-window overlay shown when a task is failed.

Forces the user to manually type a 50-character alphanumeric string
with no clipboard paste allowed, making acknowledgement of failure
intentionally tedious.
"""

from __future__ import annotations

import customtkinter as ctk

from src.config import DEBUG_MODE


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_VOID       = "#050505"
BG_CARD       = "#0f0f0f"
BORDER        = "#1e1e1e"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
RED           = "#d63d3d"
RED_BRIGHT    = "#ff4444"
RED_DIM       = "#4a1a1a"
GREEN         = "#3dd68c"


class PenaltyScreen(ctk.CTkToplevel):
    """
    Non-dismissible overlay shown when creature health is depleted
    by a failed task. Dismissed only by typing the exact penalty string.
    """

    def __init__(
        self,
        parent: ctk.CTk,
        penalty_string: str,
        health_lost: int,
        on_unlock: callable,
        interception_duration: int = 15,
    ) -> None:
        super().__init__(parent)
        self._penalty_string = penalty_string
        self._health_lost = health_lost
        self._on_unlock = on_unlock
        self._interception_duration = interception_duration

        self.title("DISCIPLINE  BREACH")
        self.geometry("700x560")
        self.resizable(False, False)
        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", lambda: None)
        self.attributes("-topmost", True)

        self._build_ui()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_VOID)

        # Red top rule — full alarm
        ctk.CTkFrame(self, fg_color=RED, height=3, corner_radius=0).pack(fill="x")

        # Header
        ctk.CTkLabel(
            self,
            text="DISCIPLINE  BREACH",
            font=("Courier", 28, "bold"),
            text_color=RED,
        ).pack(pady=(32, 4))

        ctk.CTkLabel(
            self,
            text=f"task failed  /  {self._health_lost} HP  deducted",
            font=("Menlo", 11),
            text_color=TEXT_DIM,
        ).pack(pady=(0, 0))

        # Penalty instruction card
        penalty_wrapper = ctk.CTkFrame(self, fg_color="transparent")
        penalty_wrapper.pack(fill="x", padx=52, pady=(20, 0))

        ctk.CTkFrame(
            penalty_wrapper,
            fg_color=RED,
            width=3,
            corner_radius=0,
        ).pack(side="left", fill="y")

        penalty_card = ctk.CTkFrame(
            penalty_wrapper,
            fg_color=BG_CARD,
            corner_radius=0,
        )
        penalty_card.pack(side="left", fill="both", expand=True)

        ctk.CTkLabel(
            penalty_card,
            text="DOPAMINE  FAST  REQUIRED",
            font=("Courier", 13, "bold"),
            text_color=RED,
        ).pack(pady=(14, 4))

        ctk.CTkLabel(
            penalty_card,
            text=(
                "No social media.  No YouTube.  No entertainment.\n"
                "Sit with the discomfort.  You chose this."
            ),
            font=("Menlo", 11),
            text_color=TEXT_DIM,
            justify="center",
        ).pack(pady=(0, 14))

        # Typing challenge (initially hidden behind breathing phase)
        ctk.CTkLabel(
            self,
            text="type the following string exactly to acknowledge and continue:",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        ).pack(pady=(22, 6))

        self._challenge_frame = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=0)
        self._challenge_frame.pack(padx=52, pady=(0, 12), fill="x")

        self._challenge_label = ctk.CTkLabel(
            self._challenge_frame,
            text=self._penalty_string,
            font=("Menlo", 13, "bold"),
            text_color=AMBER,
            wraplength=560,
            justify="center",
        )
        self._challenge_label.pack(padx=16, pady=12)

        self._typed_var = ctk.StringVar()
        self._typed_var.trace_add("write", self._on_type)

        self._entry = ctk.CTkEntry(
            self,
            textvariable=self._typed_var,
            width=560,
            height=42,
            font=("Menlo", 12),
            fg_color=BG_VOID,
            border_color=RED_DIM,
            border_width=1,
            text_color=TEXT_WARM,
            placeholder_text="type here  —  no pasting",
            corner_radius=0,
        )
        self._entry.pack(pady=(0, 4))

        self._entry.bind("<<Paste>>", lambda e: "break")
        self._entry.bind("<Control-v>", lambda e: "break")
        self._entry.bind("<Command-v>", lambda e: "break")
        self._entry.bind("<Control-V>", lambda e: "break")
        self._entry.bind("<Button-2>", lambda e: "break")

        self._progress_label = ctk.CTkLabel(
            self,
            text="0 / 50 characters",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        )
        self._progress_label.pack()

        self._status_label = ctk.CTkLabel(
            self,
            text="",
            font=("Menlo", 11),
            text_color=RED_BRIGHT,
        )
        self._status_label.pack(pady=(4, 0))

        # Initially hide challenge until breathing phase completes
        self._challenge_frame.pack_forget()
        self._entry.pack_forget()
        self._progress_label.pack_forget()
        self._status_label.pack_forget()

        # Breathing phase
        import tkinter
        self._breathing_frame = ctk.CTkFrame(self, fg_color=BG_VOID, corner_radius=0)
        self._breathing_frame.pack(pady=(24, 0), fill="both", expand=True)

        self._breathing_canvas = tkinter.Canvas(
            self._breathing_frame,
            width=200, height=180, bg=BG_VOID, highlightthickness=0
        )
        self._breathing_canvas.pack(pady=16)

        self._breathing_label = ctk.CTkLabel(
            self._breathing_frame,
            text=f"MANDATORY  PAUSE  /  {self._interception_duration}s",
            font=("Courier", 13, "bold"),
            text_color=RED,
        )
        self._breathing_label.pack()

        ctk.CTkLabel(
            self._breathing_frame,
            text="breathe  —  acknowledge what you did",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        ).pack(pady=(4, 0))

        self._breathing_time = self._interception_duration
        self._breathing_phase = 0.0
        self._breathing_dir = 1

        self._breathing_tick()
        self._countdown_tick()

        if DEBUG_MODE:
            ctk.CTkButton(
                self,
                text="DEV",
                command=self._unlock,
                width=56,
                height=22,
                font=("Courier", 10, "bold"),
                fg_color="#e07c38",
                hover_color="#f09050",
                text_color="#080808",
                corner_radius=0,
            ).place(relx=1.0, rely=0.0, anchor="ne", x=-10, y=10)

    # ------------------------------------------------------------------
    # Breathing Animation & Countdown
    # ------------------------------------------------------------------

    def _breathing_tick(self) -> None:
        if not hasattr(self, "_breathing_canvas") or not self._breathing_canvas.winfo_exists():
            return

        self._breathing_phase += self._breathing_dir * 0.022
        if self._breathing_phase >= 1.0:
            self._breathing_phase = 1.0
            self._breathing_dir = -1
        elif self._breathing_phase <= 0.0:
            self._breathing_phase = 0.0
            self._breathing_dir = 1

        r_min = 36
        r_max = 80
        r = r_min + (r_max - r_min) * self._breathing_phase
        c = 100

        self._breathing_canvas.delete("all")

        # Outer ghost ring
        ghost_r = r_max
        self._breathing_canvas.create_oval(
            c - ghost_r, c - ghost_r, c + ghost_r, c + ghost_r,
            outline=RED_DIM, width=1
        )

        # Pulsing main circle
        self._breathing_canvas.create_oval(
            c - r, c - r, c + r, c + r,
            outline=RED, width=2
        )

        # Center dot
        self._breathing_canvas.create_oval(
            c - 3, c - 3, c + 3, c + 3,
            fill=RED, outline=""
        )

        self.after(40, self._breathing_tick)

    def _countdown_tick(self) -> None:
        if not hasattr(self, "_breathing_label") or not self._breathing_label.winfo_exists():
            return

        self._breathing_label.configure(
            text=f"MANDATORY  PAUSE  /  {self._breathing_time}s"
        )
        if self._breathing_time > 0:
            self._breathing_time -= 1
            self.after(1000, self._countdown_tick)
        else:
            self._reveal_challenge()

    def _reveal_challenge(self) -> None:
        self._breathing_frame.pack_forget()
        self._breathing_frame.destroy()

        self._challenge_frame.pack(padx=52, pady=(0, 12), fill="x")
        self._entry.pack(pady=(0, 4))
        self._progress_label.pack()
        self._status_label.pack(pady=(4, 0))

    # ------------------------------------------------------------------
    # Typing logic
    # ------------------------------------------------------------------

    def _on_type(self, *_) -> None:
        typed = self._typed_var.get()
        n = len(typed)
        target = self._penalty_string

        self._progress_label.configure(text=f"{n} / {len(target)} characters")

        if n == 0:
            self._status_label.configure(text="")
            return

        for i, ch in enumerate(typed):
            if i >= len(target) or ch != target[i]:
                self._status_label.configure(
                    text=f"mismatch at position {i + 1}",
                    text_color=RED_BRIGHT,
                )
                return

        if n == len(target):
            self._status_label.configure(
                text="correct  —  unlocking...", text_color=GREEN
            )
            self.after(600, self._unlock)
        else:
            self._status_label.configure(
                text=f"{n} / {len(target)} correct",
                text_color=AMBER,
            )

    def _unlock(self) -> None:
        self._on_unlock()
        self.destroy()
