"""
main_screen.py — 2-column macOS shell (companion sidebar + workspace).
"""

from __future__ import annotations

from datetime import date, timedelta

import customtkinter as ctk

from src.config import DEBUG_MODE
from src.ui.creature_widget import CreatureWidget
from src.ui.penalty_screen import PenaltyScreen
from src.ui.stats_widget import StatsWidget
from src.ui.timetable_widget import TimetableWidget


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_BASE       = "#080808"
BG_SIDEBAR    = "#0d0d0d"
BG_WORKSPACE  = "#0d0d0d"
BORDER        = "#1e1e1e"
TAB_ACTIVE    = "#181818"
TEXT_PRIMARY  = "#f0ede8"
TEXT_MUTED    = "#666666"
AMBER         = "#e8c84a"


class MainScreen(ctk.CTkFrame):
    """Primary shell with tabbed workspace and companion sidebar."""

    _MISSED_TASK_POLL_MS = 30000

    def __init__(self, parent: ctk.CTk, data_manager, **kwargs) -> None:
        super().__init__(parent, fg_color=BG_BASE, **kwargs)
        self._dm = data_manager
        self._active_tab: str | None = None
        self._tab_frames: dict[str, ctk.CTkFrame] = {}
        self._tab_buttons: dict[str, ctk.CTkButton] = {}
        self._tab_anim_job: str | None = None
        self._missed_task_job: str | None = None
        self._penalty_visible = False
        self._display_date = date.today()

        self._build_ui()
        self._apply_display_date()
        self._set_active_tab("schedule", animate=False)
        self._check_existing_penalty()
        self._start_missed_task_monitor()

    def _build_ui(self) -> None:
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3, uniform="shell")
        self.grid_columnconfigure(1, weight=7, uniform="shell")

        sidebar = ctk.CTkFrame(
            self,
            fg_color=BG_SIDEBAR,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(12, 5), pady=12)
        sidebar.grid_rowconfigure(0, weight=1)
        sidebar.grid_columnconfigure(0, weight=1)

        self._creature = CreatureWidget(
            sidebar,
            self._dm,
            on_add_task=self._focus_add_task,
        )
        self._creature.grid(row=0, column=0, sticky="nsew")

        workspace = ctk.CTkFrame(
            self,
            fg_color=BG_WORKSPACE,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        workspace.grid(row=0, column=1, sticky="nsew", padx=(5, 12), pady=12)
        workspace.grid_rowconfigure(1, weight=1)
        workspace.grid_columnconfigure(0, weight=1)

        self._build_workspace_header(workspace)
        self._build_tab_views(workspace)

    def _build_workspace_header(self, workspace: ctk.CTkFrame) -> None:
        # Combined header wrapper — amber rule + nav strip
        header_wrap = ctk.CTkFrame(workspace, fg_color="#0d0d0d", corner_radius=0)
        header_wrap.grid(row=0, column=0, sticky="ew")
        header_wrap.grid_columnconfigure(0, weight=1)

        # Amber 2px rule at the very top
        ctk.CTkFrame(
            header_wrap, fg_color=AMBER, height=2, corner_radius=0
        ).pack(fill="x")

        # Nav + tabs strip
        header = ctk.CTkFrame(header_wrap, fg_color="transparent", height=48)
        header.pack(fill="x")
        header.grid_columnconfigure(1, weight=1)
        header.grid_propagate(False)

        nav = ctk.CTkFrame(header, fg_color="transparent")
        nav.grid(row=0, column=0, sticky="w", padx=(14, 0), pady=10)

        ctk.CTkButton(
            nav,
            text="◂",
            command=lambda: self._shift_date(-1),
            width=24,
            height=24,
            font=("Menlo", 11, "bold"),
            fg_color="transparent",
            hover_color="#1c1c1c",
            text_color=TEXT_MUTED,
            corner_radius=0,
        ).pack(side="left", padx=(0, 4))

        self._date_label = ctk.CTkLabel(
            nav,
            text="",
            font=("Menlo", 11),
            text_color=AMBER,
        )
        self._date_label.pack(side="left")

        ctk.CTkButton(
            nav,
            text="▸",
            command=lambda: self._shift_date(1),
            width=24,
            height=24,
            font=("Menlo", 11, "bold"),
            fg_color="transparent",
            hover_color="#1c1c1c",
            text_color=TEXT_MUTED,
            corner_radius=0,
        ).pack(side="left", padx=(4, 0))

        tabs = ctk.CTkFrame(header, fg_color="transparent")
        tabs.grid(row=0, column=1, sticky="e", padx=(0, 4), pady=12)

        self._tab_buttons["schedule"] = ctk.CTkButton(
            tabs,
            text="SCHEDULE",
            command=lambda: self._set_active_tab("schedule"),
            width=88,
            height=28,
            font=("Courier", 11, "bold"),
            corner_radius=0,
        )
        self._tab_buttons["schedule"].pack(side="left", padx=(0, 2))

        self._tab_buttons["performance"] = ctk.CTkButton(
            tabs,
            text="PERFORMANCE",
            command=lambda: self._set_active_tab("performance"),
            width=104,
            height=28,
            font=("Courier", 11, "bold"),
            corner_radius=0,
        )
        self._tab_buttons["performance"].pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            tabs,
            text="CONFIG",
            command=self._show_settings,
            width=60,
            height=28,
            font=("Courier", 11, "bold"),
            fg_color="transparent",
            hover_color="#1c1c1c",
            text_color=TEXT_MUTED,
            corner_radius=0,
        ).pack(side="left", padx=(0, 10))

        if DEBUG_MODE:
            ctk.CTkButton(
                tabs,
                text="DEV",
                command=self._dev_bypass_penalty,
                width=40,
                height=28,
                font=("Courier", 10, "bold"),
                fg_color="transparent",
                hover_color="#1c1c1c",
                text_color="#e07c38",
                border_color="#e07c38",
                border_width=1,
                corner_radius=0,
            ).pack(side="left", padx=(0, 4))

    def _build_tab_views(self, workspace: ctk.CTkFrame) -> None:
        host = ctk.CTkFrame(workspace, fg_color="transparent")
        host.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        host.pack_propagate(False)

        schedule_view = ctk.CTkFrame(host, fg_color="transparent")
        schedule_view.place(relx=0, rely=0, relwidth=1, relheight=1, x=0)

        self._timetable = TimetableWidget(
            schedule_view,
            self._dm,
            on_task_failed=self._show_penalty,
            on_data_changed=self.refresh_all,
        )
        self._timetable.pack(fill="both", expand=True)

        performance_view = ctk.CTkFrame(host, fg_color="transparent")
        performance_view.place(relx=0, rely=0, relwidth=1, relheight=1, x=0)

        self._stats = StatsWidget(performance_view, self._dm)
        self._stats.pack(fill="both", expand=True)

        self._tab_frames = {
            "schedule": schedule_view,
            "performance": performance_view,
        }

    def _set_active_tab(self, tab: str, animate: bool = True) -> None:
        if tab not in self._tab_frames or tab == self._active_tab:
            return

        if self._tab_anim_job:
            self.after_cancel(self._tab_anim_job)
            self._tab_anim_job = None
            for frame in self._tab_frames.values():
                frame.place_configure(x=0)

        previous = self._tab_frames.get(self._active_tab) if self._active_tab else None
        current = self._tab_frames[tab]
        self._active_tab = tab
        self._style_tab_buttons()

        if not animate or previous is None:
            current.place_configure(x=0)
            current.lift()
            return

        current.place_configure(x=20)
        current.lift()
        self._animate_tab_transition(previous, current, step=0, total_steps=8)

    def _animate_tab_transition(
        self,
        previous: ctk.CTkFrame,
        current: ctk.CTkFrame,
        step: int,
        total_steps: int,
    ) -> None:
        progress = step / total_steps
        eased = 1 - (1 - progress) ** 3

        current.place_configure(x=int((1 - eased) * 20))
        previous.place_configure(x=-int(eased * 10))

        if step < total_steps:
            self._tab_anim_job = self.after(
                14,
                lambda: self._animate_tab_transition(previous, current, step + 1, total_steps),
            )
            return

        previous.place_configure(x=0)
        current.place_configure(x=0)
        previous.lower()
        self._tab_anim_job = None

    def _style_tab_buttons(self) -> None:
        for tab, btn in self._tab_buttons.items():
            active = tab == self._active_tab
            btn.configure(
                fg_color=TAB_ACTIVE if active else "transparent",
                hover_color=TAB_ACTIVE,
                text_color=AMBER if active else TEXT_MUTED,
            )

    def _shift_date(self, days: int) -> None:
        self._display_date += timedelta(days=days)
        self._apply_display_date()

    def _apply_display_date(self) -> None:
        pretty = self._display_date.strftime("[ %a  %d.%m.%Y ]").upper()
        self._date_label.configure(text=pretty)
        date_iso = self._display_date.isoformat()
        self._creature.set_display_date(date_iso)
        self._timetable.set_display_date(date_iso)

    def _focus_add_task(self) -> None:
        self._set_active_tab("schedule")
        self._timetable.focus_manual_entry()

    def _start_missed_task_monitor(self) -> None:
        self._schedule_missed_task_poll()

    def _schedule_missed_task_poll(self) -> None:
        self._missed_task_job = self.after(self._MISSED_TASK_POLL_MS, self._handle_missed_tasks)

    def _handle_missed_tasks(self) -> None:
        try:
            if not self._dm.penalty_active and not self._penalty_visible:
                from src.penalty_service import (
                    calculate_health_deduction,
                    check_missed_tasks,
                    generate_penalty_string,
                )

                missed = check_missed_tasks(self._dm.get_today_tasks())
                if missed:
                    for task in missed:
                        self._dm.mark_task(task["id"], "failed")
                    self._dm.deplete_health(calculate_health_deduction(len(missed)))
                    self._dm.set_penalty(generate_penalty_string())
                    self._dm.save()
                    self.refresh_all()
                    self._show_penalty()
        finally:
            self._schedule_missed_task_poll()

    def _check_existing_penalty(self) -> None:
        if self._dm.penalty_active:
            self.after(250, self._show_penalty)

    def _show_penalty(self) -> None:
        if self._penalty_visible:
            return
        self._penalty_visible = True

        from src.penalty_service import calculate_health_deduction

        PenaltyScreen(
            parent=self.winfo_toplevel(),
            penalty_string=self._dm.penalty_string,
            health_lost=calculate_health_deduction(1),
            on_unlock=self._on_penalty_cleared,
            interception_duration=self._dm.impulse_interception_duration,
        )

    def _on_penalty_cleared(self) -> None:
        self._penalty_visible = False
        self._dm.clear_penalty()
        self._dm.save()
        self.refresh_all()

    def _show_settings(self) -> None:
        from src.ui.settings_screen import SettingsScreen

        SettingsScreen(
            parent=self.winfo_toplevel(),
            data_manager=self._dm,
            on_save=self.refresh_all,
        )

    def _dev_bypass_penalty(self) -> None:
        self._penalty_visible = False
        self._dm.clear_penalty()
        self._dm.save()
        self.refresh_all()

    def refresh_all(self) -> None:
        self._creature.refresh()
        self._timetable.refresh()
        self._stats.refresh()
