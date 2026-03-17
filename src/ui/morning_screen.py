"""
morning_screen.py — Daily morning interrogation gate.

Layout:
  - Fixed header (amber rule + title + subtitle + amber divider) packed at top
  - Fixed footer (error label + submit button) packed at bottom
  - CTkScrollableFrame in the middle fills all remaining space for Q blocks

This guarantees the "BEGIN THE DAY" button is always visible regardless of
window size or how much text the user types, and text wraps correctly.
"""

from __future__ import annotations

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_VOID       = "#080808"
BG_CARD       = "#111111"
BG_DIALOG     = "#0e0e0e"
BORDER        = "#1e1e1e"
BORDER_SOFT   = "#252525"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
RED           = "#d63d3d"
GREEN         = "#4ab87c"


# ─────────────────────────────────────────────────────────────────────────────
# TaskBreakdownDialog
# ─────────────────────────────────────────────────────────────────────────────

class TaskBreakdownDialog(ctk.CTkToplevel):
    """
    Shown when the AI determines the morning task is too complex.
    Offers the user the choice to keep the single task or split into subtasks.
    """

    def __init__(
        self,
        parent: ctk.CTk,
        task_title: str,
        subtasks: list[str],
        on_keep: callable,
        on_breakdown: callable,
    ) -> None:
        super().__init__(parent)
        self._task_title = task_title
        self._subtasks = subtasks
        self._on_keep = on_keep
        self._on_breakdown = on_breakdown

        self.title("TASK SCOPE CHECK")
        self.geometry("580x420")
        self.resizable(False, False)
        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._keep)

        self._build_ui()

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_VOID)

        ctk.CTkFrame(self, fg_color=AMBER, height=3, corner_radius=0).pack(fill="x")

        # Header
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=36, pady=(24, 0))

        ctk.CTkLabel(
            header,
            text="TASK SCOPE CHECK",
            font=("Courier", 18, "bold"),
            text_color=TEXT_WARM,
        ).pack(side="left")

        ctk.CTkLabel(
            header,
            text="⚠",
            font=("Menlo", 18),
            text_color=AMBER,
        ).pack(side="right", pady=4)

        ctk.CTkLabel(
            self,
            text="This goal looks like it spans multiple deliverables. Break it down?",
            font=("Menlo", 10),
            text_color=TEXT_MUTED,
            wraplength=508,
            justify="left",
            anchor="w",
        ).pack(pady=(6, 16), padx=36, anchor="w")

        ctk.CTkFrame(self, fg_color=AMBER_DARK, height=1, corner_radius=0).pack(
            fill="x", padx=36
        )

        # Scrollable middle section
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        scroll.pack(fill="both", expand=True, padx=36, pady=(12, 0))

        # Original task
        orig_frame = ctk.CTkFrame(scroll, fg_color=BG_CARD, corner_radius=0,
                                  border_width=1, border_color=BORDER)
        orig_frame.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            orig_frame,
            text="IDENTIFIED GOAL",
            font=("Courier", 9, "bold"),
            text_color=TEXT_DIM,
        ).pack(anchor="w", padx=14, pady=(10, 2))

        ctk.CTkLabel(
            orig_frame,
            text=self._task_title,
            font=("Courier", 11),
            text_color=TEXT_WARM,
            wraplength=460,
            justify="left",
            anchor="w",
        ).pack(fill="x", padx=14, pady=(0, 12))

        # Subtasks
        if self._subtasks:
            ctk.CTkLabel(
                scroll,
                text="SUGGESTED BREAKDOWN",
                font=("Courier", 9, "bold"),
                text_color=TEXT_DIM,
            ).pack(anchor="w", pady=(0, 6))

            for i, st in enumerate(self._subtasks, 1):
                row = ctk.CTkFrame(scroll, fg_color="transparent")
                row.pack(fill="x", pady=2)

                ctk.CTkLabel(
                    row,
                    text=f"{i}.",
                    font=("Menlo", 10),
                    text_color=AMBER_DARK,
                    width=20,
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=st,
                    font=("Menlo", 10),
                    text_color=TEXT_MUTED,
                    wraplength=440,
                    justify="left",
                    anchor="w",
                ).pack(side="left", fill="x", expand=True)

        # Pinned buttons at bottom
        btn_row = ctk.CTkFrame(self, fg_color="transparent")
        btn_row.pack(fill="x", padx=36, pady=(12, 28))
        btn_row.grid_columnconfigure(0, weight=1)
        btn_row.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            btn_row,
            text="KEEP AS-IS",
            command=self._keep,
            height=40,
            font=("Courier", 11, "bold"),
            fg_color="transparent",
            hover_color="#1c1c1c",
            text_color=TEXT_MUTED,
            border_width=1,
            border_color=BORDER_SOFT,
            corner_radius=0,
        ).grid(row=0, column=0, sticky="ew", padx=(0, 6))

        ctk.CTkButton(
            btn_row,
            text="BREAK IT DOWN  →",
            command=self._breakdown,
            height=40,
            font=("Courier", 11, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#080808",
            corner_radius=0,
        ).grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _keep(self) -> None:
        self._on_keep()
        self.destroy()

    def _breakdown(self) -> None:
        self._on_breakdown()
        self.destroy()


# ─────────────────────────────────────────────────────────────────────────────
# MorningScreen
# ─────────────────────────────────────────────────────────────────────────────

class MorningScreen(ctk.CTkToplevel):
    """
    Full-screen gate that presents two daily reflection questions.

    Layout strategy:
      - Header and footer are packed with pack() at top/bottom respectively
        so they are ALWAYS visible.
      - A CTkScrollableFrame fills the middle — question blocks live inside it.
      - This means the submit button can never scroll off screen.
    """

    def __init__(
        self,
        parent: ctk.CTk,
        questions: list[str],
        on_complete: callable,
        data_manager=None,
    ) -> None:
        super().__init__(parent)
        self._questions = questions
        self._on_complete = on_complete
        self._dm = data_manager

        self.title("MORNING INTERROGATION")
        self.geometry("680x640")
        self.minsize(560, 500)
        self.resizable(True, True)
        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", self._skip)
        self.bind("<Escape>", lambda _e: self._skip())

        self._build_ui()

    # ------------------------------------------------------------------
    # UI Construction — header → scrollable questions → pinned footer
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_VOID)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ── Top: header section (never scrolls away) ──────────────────
        top = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        top.grid(row=0, column=0, sticky="ew")
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkFrame(top, fg_color=AMBER, height=3, corner_radius=0).grid(
            row=0, column=0, sticky="ew"
        )

        header = ctk.CTkFrame(top, fg_color="transparent")
        header.grid(row=1, column=0, sticky="ew", padx=40, pady=(22, 0))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="MORNING  INTERROGATION",
            font=("Courier", 22, "bold"),
            text_color=TEXT_WARM,
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            header,
            text=self._today_str(),
            font=("Menlo", 10),
            text_color=AMBER_DARK,
        ).grid(row=0, column=1, sticky="e")

        ctk.CTkLabel(
            top,
            text="answer both questions honestly before the day begins",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        ).grid(row=2, column=0, sticky="w", padx=40, pady=(4, 14))

        ctk.CTkFrame(top, fg_color=AMBER_DARK, height=1, corner_radius=0).grid(
            row=3, column=0, sticky="ew", padx=40
        )

        # ── Middle: scrollable question area ──────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#1e1e1e",
            scrollbar_button_hover_color="#2a2a2a",
        )
        self._scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        self._scroll.grid_columnconfigure(0, weight=1)

        self._answer_entries: list[ctk.CTkTextbox] = []
        for i, q in enumerate(self._questions[:2]):
            self._add_question_block(i + 1, q)

        # ── Bottom: error label + submit button (always visible) ───────
        footer = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        footer.grid(row=2, column=0, sticky="ew")
        footer.grid_columnconfigure(0, weight=1)

        self._error_label = ctk.CTkLabel(
            footer, text="", font=("Menlo", 10), text_color=RED
        )
        self._error_label.grid(row=0, column=0, pady=(8, 0))

        ctk.CTkButton(
            footer,
            text="BEGIN  THE  DAY  →",
            command=self._submit,
            height=48,
            font=("Courier", 13, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#080808",
            corner_radius=0,
        ).grid(row=1, column=0, sticky="ew", padx=40, pady=(6, 24))

    def _add_question_block(self, number: int, question: str) -> None:
        wrapper = ctk.CTkFrame(self._scroll, fg_color="transparent")
        wrapper.grid(row=number - 1, column=0, sticky="ew", padx=40, pady=(14, 0))
        wrapper.grid_columnconfigure(1, weight=1)

        # Amber left accent bar
        ctk.CTkFrame(
            wrapper,
            fg_color=AMBER_DARK,
            width=3,
            corner_radius=0,
        ).grid(row=0, column=0, sticky="ns")

        frame = ctk.CTkFrame(wrapper, fg_color=BG_CARD, corner_radius=0)
        frame.grid(row=0, column=1, sticky="ew")
        frame.grid_columnconfigure(0, weight=1)

        # Question label — wraplength updated dynamically on window resize
        q_label = ctk.CTkLabel(
            frame,
            text=f"Q{number}  /  {question}",
            font=("Courier", 11),
            text_color=TEXT_MUTED,
            wraplength=540,
            justify="left",
            anchor="w",
        )
        q_label.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        entry = ctk.CTkTextbox(
            frame,
            height=90,
            font=("Courier", 11),
            fg_color=BG_VOID,
            text_color=TEXT_WARM,
            border_color=BORDER_SOFT,
            border_width=1,
            scrollbar_button_color="#1e1e1e",
            corner_radius=0,
            wrap="word",
        )
        entry.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 12))

        # Belt-and-braces word wrap on the underlying tk.Text widget
        try:
            entry._textbox.configure(wrap="word")
        except Exception:
            pass

        self._answer_entries.append(entry)

    # ------------------------------------------------------------------
    # Submit
    # ------------------------------------------------------------------

    def _submit(self) -> None:
        answers = [e.get("1.0", "end").strip() for e in self._answer_entries]
        if any(len(a) < 3 for a in answers):
            self._error_label.configure(
                text="✕  answer both questions before continuing"
            )
            return

        # Persist the ritual
        if self._dm is not None:
            try:
                self._dm.save_morning_ritual(answers)
            except Exception:
                pass  # Never block the user from starting their day

        self._on_complete(answers)
        self.destroy()

    def _skip(self) -> None:
        """Allow the user to close/escape without answering — skips the ritual."""
        self._on_complete(["", ""])
        self.destroy()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _today_str() -> str:
        from datetime import date
        return date.today().strftime("%a  %d.%m.%Y").upper()
