"""
creature_widget.py — Companion sidebar with pet card, compact lists, and add action.
"""

from __future__ import annotations

from datetime import date
from typing import Callable

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_SIDEBAR    = "#0d0d0d"
BG_CARD       = "#121212"
BG_ITEM       = "#161616"
BORDER        = "#1e1e1e"
BORDER_SOFT   = "#252525"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
GREEN         = "#3dd68c"
RED           = "#d63d3d"
ORANGE        = "#e07c38"


HEALTH_TIERS = [
    (100, 3, "🐝", "THRIVING",  GREEN),
    (75,  0, "🐝", "STEADY",    GREEN),
    (50,  0, "🐝", "SLIPPING",  ORANGE),
    (1,   0, "🐝", "FAILING",   RED),
    (0,   0, "💀", "CRITICAL",  RED),
]


def _get_tier(health: int, streak: int) -> tuple[str, str, str]:
    for min_hp, min_streak, emoji, label, color in HEALTH_TIERS:
        if health >= min_hp and streak >= min_streak:
            return emoji, label, color
    return "💀", "CRITICAL", RED


class CreatureWidget(ctk.CTkFrame):
    """
    Companion sidebar:
      - Pet status card
      - Current/completed compact task lists
      - Sticky bottom add action
    """

    def __init__(
        self,
        parent,
        data_manager,
        on_add_task: Callable[[], None] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(parent, fg_color=BG_SIDEBAR, **kwargs)
        self._dm = data_manager
        self._on_add_task = on_add_task
        self._date_iso = date.today().isoformat()

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self._build_pet_card()
        self._build_task_lists()
        self._build_bottom_action()

    def _build_pet_card(self) -> None:
        card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        card.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 8))
        card.grid_columnconfigure(0, weight=1)

        # Section label
        ctk.CTkLabel(
            card,
            text="BEE STATUS",
            font=("Courier", 10, "bold"),
            text_color=TEXT_DIM,
        ).grid(row=0, column=0, sticky="w", padx=12, pady=(10, 0))

        self._pet_emoji = ctk.CTkLabel(
            card,
            text="🐝",
            font=("Apple Color Emoji", 56),
        )
        self._pet_emoji.grid(row=1, column=0, pady=(6, 2))

        self._status = ctk.CTkLabel(
            card,
            text="THRIVING",
            font=("Courier", 13, "bold"),
            text_color=GREEN,
        )
        self._status.grid(row=2, column=0, pady=(0, 8))

        # HP row
        hp_row = ctk.CTkFrame(card, fg_color="transparent")
        hp_row.grid(row=3, column=0, sticky="ew", padx=12)
        hp_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            hp_row,
            text="HP",
            font=("Menlo", 10, "bold"),
            text_color=TEXT_DIM,
        ).grid(row=0, column=0, sticky="w")

        self._hp_value = ctk.CTkLabel(
            hp_row,
            text="100 / 100",
            font=("Menlo", 10),
            text_color=TEXT_MUTED,
        )
        self._hp_value.grid(row=0, column=1, sticky="e")

        # Stark full-width progress bar
        self._hp_bar = ctk.CTkProgressBar(
            card,
            height=6,
            corner_radius=0,
            fg_color="#1a1a1a",
            progress_color=GREEN,
        )
        self._hp_bar.grid(row=4, column=0, sticky="ew", padx=0, pady=(6, 0))

        # Streak + summary
        meta_row = ctk.CTkFrame(card, fg_color="transparent")
        meta_row.grid(row=5, column=0, sticky="ew", padx=12, pady=(6, 10))
        meta_row.grid_columnconfigure(1, weight=1)

        self._summary = ctk.CTkLabel(
            meta_row,
            text="0 / 0 tasks",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        )
        self._summary.grid(row=0, column=0, sticky="w")

        self._streak_label = ctk.CTkLabel(
            meta_row,
            text="STREAK: 0",
            font=("Menlo", 10),
            text_color=AMBER_DARK,
        )
        self._streak_label.grid(row=0, column=1, sticky="e")

    def _build_task_lists(self) -> None:
        shell = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        shell.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        shell.grid_columnconfigure(0, weight=1)
        shell.grid_rowconfigure(1, weight=1)

        self._list_scroll = ctk.CTkScrollableFrame(
            shell,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#2a2a2a",
            scrollbar_button_hover_color="#3a3a3a",
        )
        self._list_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

    def _build_bottom_action(self) -> None:
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=2, column=0, sticky="sew", padx=12, pady=(0, 12))
        btn_frame.grid_columnconfigure(0, weight=1)

        # Thin amber rule above the button
        ctk.CTkFrame(btn_frame, fg_color=AMBER_DARK, height=1, corner_radius=0).grid(
            row=0, column=0, sticky="ew", pady=(0, 8)
        )

        ctk.CTkButton(
            btn_frame,
            text="+ ADD TASK",
            command=self._handle_add_action,
            height=36,
            font=("Courier", 11, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#0a0a0a",
            corner_radius=0,
        ).grid(row=1, column=0, sticky="ew")

    def _handle_add_action(self) -> None:
        if self._on_add_task:
            self._on_add_task()

    def set_display_date(self, date_iso: str) -> None:
        self._date_iso = date_iso
        self._render_task_lists()

    def refresh(self) -> None:
        self._render_pet_state()
        self._render_task_lists()

    def _render_pet_state(self) -> None:
        health = self._dm.health
        max_hp = self._dm.max_health
        streak = self._dm.current_streak
        emoji, label, color = _get_tier(health, streak)

        self._pet_emoji.configure(text=emoji)
        self._status.configure(text=label, text_color=color)
        self._hp_value.configure(text=f"{health} / {max_hp}")
        self._hp_bar.configure(progress_color=color)
        self._hp_bar.set(health / max_hp if max_hp else 0)

        streak_color = AMBER if streak >= 3 else (TEXT_MUTED if streak > 0 else TEXT_DIM)
        self._streak_label.configure(text=f"STREAK: {streak}", text_color=streak_color)

        tasks = self._dm.get_tasks_for_date(self._date_iso)
        total = len(tasks)
        done = sum(1 for t in tasks if t.get("status") == "completed")
        self._summary.configure(text=f"{done} / {total} tasks")

    def _render_task_lists(self) -> None:
        for child in self._list_scroll.winfo_children():
            child.destroy()

        tasks = sorted(
            self._dm.get_tasks_for_date(self._date_iso),
            key=lambda t: t.get("start_time", ""),
        )
        current = [t for t in tasks if t.get("status") == "pending"]
        completed = [t for t in tasks if t.get("status") in {"completed", "failed"}]

        self._render_list_header("ACTIVE", len(current))
        if current:
            for task in current[:8]:
                self._render_task_item(task, color=AMBER)
        else:
            self._render_empty_row("no active tasks")

        self._render_list_header("DONE", len(completed), top_pad=10)
        if completed:
            for task in completed[:8]:
                color = GREEN if task.get("status") == "completed" else RED
                self._render_task_item(task, color=color)
        else:
            self._render_empty_row("nothing yet")

    def _render_list_header(self, title: str, count: int, top_pad: int = 4) -> None:
        row = ctk.CTkFrame(self._list_scroll, fg_color="transparent")
        row.pack(fill="x", pady=(top_pad, 3), padx=4)
        ctk.CTkLabel(
            row,
            text=title,
            font=("Courier", 9, "bold"),
            text_color=TEXT_DIM,
        ).pack(side="left")
        ctk.CTkLabel(
            row,
            text=str(count),
            font=("Menlo", 9),
            text_color=TEXT_DIM,
        ).pack(side="right")

    def _render_task_item(self, task: dict, color: str) -> None:
        # Wrapper with left-side accent bar
        wrapper = ctk.CTkFrame(
            self._list_scroll,
            fg_color=BG_ITEM,
            corner_radius=0,
        )
        wrapper.pack(fill="x", pady=1)

        # Left accent bar (3px colored stripe)
        ctk.CTkFrame(
            wrapper,
            fg_color=color,
            width=3,
            corner_radius=0,
        ).pack(side="left", fill="y")

        inner = ctk.CTkFrame(wrapper, fg_color="transparent")
        inner.pack(side="left", fill="both", expand=True, padx=(8, 8), pady=5)
        inner.grid_columnconfigure(0, weight=1)

        title = str(task.get("title", "Untitled"))[:22]
        ctk.CTkLabel(
            inner,
            text=title,
            font=("Courier", 11),
            text_color=TEXT_WARM,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            wrapper,
            text=task.get("start_time", "--:--"),
            font=("Menlo", 9),
            text_color=TEXT_DIM,
            width=44,
        ).pack(side="right", padx=(0, 8))

    def _render_empty_row(self, text: str) -> None:
        ctk.CTkLabel(
            self._list_scroll,
            text=text,
            font=("Menlo", 10),
            text_color=TEXT_DIM,
            anchor="w",
        ).pack(fill="x", padx=10, pady=2)
