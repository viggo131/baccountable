"""
stats_widget.py — Performance tab content.
"""

from __future__ import annotations

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_PANEL      = "#0d0d0d"
BG_CARD       = "#111111"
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


class StatsWidget(ctk.CTkFrame):
    """Weekly and monthly performance summaries."""

    def __init__(self, parent, data_manager, **kwargs) -> None:
        super().__init__(parent, fg_color=BG_PANEL, **kwargs)
        self._dm = data_manager
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        # Header section
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 16))

        ctk.CTkLabel(
            header,
            text="PERFORMANCE",
            font=("Courier", 18, "bold"),
            text_color=TEXT_WARM,
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="weekly consistency  /  30-day health trends",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        ).pack(anchor="w", pady=(4, 0))

        # Amber rule
        ctk.CTkFrame(self, fg_color=AMBER_DARK, height=1, corner_radius=0).grid(
            row=1, column=0, sticky="ew", padx=20
        )

        self._weekly_card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        self._weekly_card.grid(row=2, column=0, sticky="ew", padx=20, pady=(16, 0))

        self._monthly_card = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        self._monthly_card.grid(row=3, column=0, sticky="ew", padx=20, pady=(12, 20))

    def refresh(self) -> None:
        self._render_weekly()
        self._render_monthly()

    def _render_weekly(self) -> None:
        for child in self._weekly_card.winfo_children():
            child.destroy()

        # Top accent bar
        ctk.CTkFrame(
            self._weekly_card, fg_color=AMBER, height=2, corner_radius=0
        ).pack(fill="x")

        ctk.CTkLabel(
            self._weekly_card,
            text="LAST  7  DAYS",
            font=("Courier", 10, "bold"),
            text_color=TEXT_DIM,
        ).pack(anchor="w", padx=14, pady=(10, 8))

        weekly = self._dm.get_weekly_stats()
        if not weekly:
            ctk.CTkLabel(
                self._weekly_card,
                text="no completed days yet — start your first streak",
                font=("Menlo", 11),
                text_color=TEXT_DIM,
            ).pack(anchor="w", padx=14, pady=(0, 14))
            return

        for entry in weekly:
            rate = float(entry.get("completion_rate", 0))
            row = ctk.CTkFrame(self._weekly_card, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=2)

            ctk.CTkLabel(
                row,
                text=entry.get("date", "")[-5:],
                font=("Menlo", 10),
                text_color=TEXT_MUTED,
                width=44,
            ).pack(side="left")

            bar = ctk.CTkProgressBar(
                row,
                height=8,
                corner_radius=0,
                fg_color="#161616",
                progress_color=self._bar_color(rate),
            )
            bar.pack(side="left", fill="x", expand=True, padx=(8, 8))
            bar.set(rate / 100)

            pct_color = self._bar_color(rate)
            ctk.CTkLabel(
                row,
                text=f"{rate:.0f}%",
                font=("Menlo", 10, "bold"),
                text_color=pct_color,
                width=38,
            ).pack(side="right")

        ctk.CTkFrame(
            self._weekly_card, height=10, fg_color="transparent"
        ).pack()

    def _render_monthly(self) -> None:
        for child in self._monthly_card.winfo_children():
            child.destroy()

        # Top accent bar
        ctk.CTkFrame(
            self._monthly_card, fg_color=BORDER_SOFT, height=2, corner_radius=0
        ).pack(fill="x")

        ctk.CTkLabel(
            self._monthly_card,
            text="LAST  30  DAYS",
            font=("Courier", 10, "bold"),
            text_color=TEXT_DIM,
        ).pack(anchor="w", padx=14, pady=(10, 8))

        stats = self._dm.get_monthly_stats()
        rows = [
            ("AVG  COMPLETION", f"{stats['avg_completion_rate']:.1f}%"),
            ("AVG  HEALTH",     f"{stats['avg_health']:.0f} / 100"),
            ("DAYS  TRACKED",   str(stats["days_tracked"])),
        ]

        for i, (label, value) in enumerate(rows):
            is_last = i == len(rows) - 1
            row = ctk.CTkFrame(self._monthly_card, fg_color="transparent")
            row.pack(fill="x", padx=14, pady=(0, 10 if is_last else 4))

            ctk.CTkLabel(
                row,
                text=label,
                font=("Courier", 11),
                text_color=TEXT_MUTED,
            ).pack(side="left")

            # Value badge — left-accent bar style
            badge_wrapper = ctk.CTkFrame(row, fg_color="transparent")
            badge_wrapper.pack(side="right")

            ctk.CTkFrame(
                badge_wrapper,
                fg_color=AMBER_DARK,
                width=2,
                corner_radius=0,
            ).pack(side="left", fill="y")

            ctk.CTkLabel(
                badge_wrapper,
                text=value,
                font=("Menlo", 11, "bold"),
                text_color=TEXT_WARM,
            ).pack(side="left", padx=(8, 0))

    @staticmethod
    def _bar_color(rate: float) -> str:
        if rate >= 80:
            return GREEN
        if rate >= 50:
            return ORANGE
        return RED
