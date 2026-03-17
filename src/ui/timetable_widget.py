"""
timetable_widget.py — Schedule timeline with pinned input composer.
"""

from __future__ import annotations

from datetime import date
from typing import Callable

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_PANEL          = "#0d0d0d"
BG_TIMELINE       = "#0a0a0a"
BG_CAPSULE_PENDING  = "#141414"
BG_CAPSULE_DONE     = "#0d1a12"
BG_CAPSULE_FAILED   = "#1a0d0d"
BG_COMPOSER       = "#111111"
BORDER            = "#1e1e1e"
BORDER_SOFT       = "#282828"
TEXT_WARM         = "#f0ede8"
TEXT_MUTED        = "#666666"
TEXT_DIM          = "#383838"
AMBER             = "#e8c84a"
AMBER_DARK        = "#6b5a1f"
GREEN             = "#3dd68c"
GREEN_DARK        = "#1a4a2e"
RED               = "#d63d3d"
RED_DARK          = "#4a1a1a"

NLP_PLACEHOLDER = "Describe your day in one line...  e.g. workout 07:00, deep work 09:00, lunch 13:00"


class TimetableWidget(ctk.CTkFrame):
    """
    Schedule tab:
      - Vertical timeline with compact task capsules
      - Bottom pinned composer (NLP + manual add)
    """

    def __init__(
        self,
        parent,
        data_manager,
        on_task_failed: Callable[[], None],
        on_data_changed: Callable[[], None] | None = None,
        **kwargs,
    ) -> None:
        super().__init__(parent, fg_color=BG_PANEL, **kwargs)
        self._dm = data_manager
        self._on_task_failed = on_task_failed
        self._on_data_changed = on_data_changed
        self._date_iso = date.today().isoformat()
        self._nlp_placeholder_visible = True
        self._build_ui()
        self.refresh()

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Thin amber rule at the top of the timeline section
        ctk.CTkFrame(self, fg_color=BORDER, height=1, corner_radius=0).grid(
            row=0, column=0, sticky="ew"
        )

        self._timeline_scroll = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_TIMELINE,
            corner_radius=0,
            border_width=0,
            scrollbar_button_color="#282828",
            scrollbar_button_hover_color="#3a3a3a",
        )
        self._timeline_scroll.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        # Bottom composer
        self._composer = ctk.CTkFrame(
            self,
            fg_color=BG_COMPOSER,
            corner_radius=0,
            border_width=1,
            border_color=BORDER,
        )
        self._composer.grid(row=2, column=0, sticky="ew")
        self._composer.grid_columnconfigure(0, weight=1)
        self._build_composer()

    def _build_composer(self) -> None:
        # Amber rule at top of composer
        ctk.CTkFrame(
            self._composer, fg_color=AMBER_DARK, height=1, corner_radius=0
        ).grid(row=0, column=0, sticky="ew")

        header_row = ctk.CTkFrame(self._composer, fg_color="transparent")
        header_row.grid(row=1, column=0, sticky="ew", padx=14, pady=(8, 4))
        header_row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            header_row,
            text="INPUT",
            font=("Courier", 9, "bold"),
            text_color=TEXT_DIM,
        ).grid(row=0, column=0, sticky="w")

        self._timeline_subtitle = ctk.CTkLabel(
            header_row,
            text="",
            font=("Menlo", 9),
            text_color=TEXT_DIM,
        )
        self._timeline_subtitle.grid(row=0, column=1, sticky="e")

        # NLP row
        ai_row = ctk.CTkFrame(self._composer, fg_color="transparent")
        ai_row.grid(row=2, column=0, sticky="ew", padx=14, pady=(0, 6))
        ai_row.grid_columnconfigure(0, weight=1)

        self._nlp_input = ctk.CTkTextbox(
            ai_row,
            height=60,
            font=("Courier", 11),
            fg_color="#0a0a0a",
            border_width=1,
            border_color=BORDER_SOFT,
            text_color=TEXT_DIM,
            activate_scrollbars=False,
            wrap="word",
            corner_radius=0,
        )
        self._nlp_input.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._nlp_input.insert("1.0", NLP_PLACEHOLDER)
        self._nlp_input.bind("<FocusIn>", self._on_nlp_focus_in)
        self._nlp_input.bind("<FocusOut>", self._on_nlp_focus_out)
        self._nlp_input.bind("<Control-Return>", lambda _e: self._generate_ai_schedule())

        self._nlp_btn = ctk.CTkButton(
            ai_row,
            text="GENERATE",
            command=self._generate_ai_schedule,
            width=100,
            height=36,
            corner_radius=0,
            font=("Courier", 11, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#0a0a0a",
        )
        self._nlp_btn.grid(row=0, column=1, sticky="s")

        # Manual row — placeholders implemented via focus events (textvariable
        # binding suppresses CTK's built-in placeholder, so we do it manually).
        PLACEHOLDER_COLOR = "#555555"
        manual = ctk.CTkFrame(self._composer, fg_color="transparent")
        manual.grid(row=3, column=0, sticky="ew", padx=14, pady=(0, 8))
        manual.grid_columnconfigure(0, weight=1)

        self._title_ph_active = True
        self._title_entry = ctk.CTkEntry(
            manual,
            height=32,
            font=("Courier", 11),
            fg_color="#0a0a0a",
            border_color=BORDER_SOFT,
            border_width=1,
            text_color=PLACEHOLDER_COLOR,
            corner_radius=0,
        )
        self._title_entry.insert(0, "e.g. Deep work session")
        self._title_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self._title_entry.bind("<FocusIn>",  self._on_title_focus_in)
        self._title_entry.bind("<FocusOut>", self._on_title_focus_out)
        self._title_entry.bind("<KeyRelease>", lambda _e: self._on_title_key())
        self._title_entry.bind("<Return>", lambda _e: self._add_task())

        self._start_ph_active = True
        self._start_entry = ctk.CTkEntry(
            manual,
            width=58,
            height=32,
            font=("Menlo", 11),
            fg_color="#0a0a0a",
            border_color=BORDER_SOFT,
            border_width=1,
            text_color=PLACEHOLDER_COLOR,
            corner_radius=0,
        )
        self._start_entry.insert(0, "09:00")
        self._start_entry.grid(row=0, column=1, padx=(0, 4))
        self._start_entry.bind("<FocusIn>",  lambda _e: self._entry_focus_in(self._start_entry, "09:00", AMBER, "_start_ph_active"))
        self._start_entry.bind("<FocusOut>", lambda _e: self._entry_focus_out(self._start_entry, "09:00", PLACEHOLDER_COLOR, "_start_ph_active", fmt=True))
        self._start_entry.bind("<Return>", lambda _e: self._add_task())

        self._end_ph_active = True
        self._end_entry = ctk.CTkEntry(
            manual,
            width=58,
            height=32,
            font=("Menlo", 11),
            fg_color="#0a0a0a",
            border_color=BORDER_SOFT,
            border_width=1,
            text_color=PLACEHOLDER_COLOR,
            corner_radius=0,
        )
        self._end_entry.insert(0, "10:00")
        self._end_entry.grid(row=0, column=2, padx=(0, 8))
        self._end_entry.bind("<FocusIn>",  lambda _e: self._entry_focus_in(self._end_entry, "10:00", AMBER, "_end_ph_active"))
        self._end_entry.bind("<FocusOut>", lambda _e: self._entry_focus_out(self._end_entry, "10:00", PLACEHOLDER_COLOR, "_end_ph_active", fmt=True))
        self._end_entry.bind("<Return>", lambda _e: self._add_task())

        self._add_btn = ctk.CTkButton(
            manual,
            text="ADD",
            command=self._add_task,
            width=60,
            height=32,
            font=("Courier", 11, "bold"),
            fg_color="#1e1e1e",
            hover_color="#2a2a2a",
            text_color=TEXT_DIM,
            corner_radius=0,
            state="disabled",
        )
        self._add_btn.grid(row=0, column=3)

        self._form_error = ctk.CTkLabel(
            self._composer,
            text="",
            font=("Menlo", 10),
            text_color=RED,
        )
        self._form_error.grid(row=4, column=0, sticky="w", padx=14, pady=(0, 8))

    def set_display_date(self, date_iso: str) -> None:
        self._date_iso = date_iso
        self.refresh()

    def focus_manual_entry(self) -> None:
        # Focus title entry and clear placeholder so the user can type right away
        self._on_title_focus_in(None)
        self._title_entry.focus_set()

    # ------------------------------------------------------------------
    # Focus-based placeholder helpers
    # ------------------------------------------------------------------

    def _on_title_focus_in(self, _event) -> None:
        if self._title_ph_active:
            self._title_entry.delete(0, "end")
            self._title_entry.configure(text_color=TEXT_WARM)
            self._title_ph_active = False

    def _on_title_focus_out(self, _event) -> None:
        if not self._title_entry.get().strip():
            self._title_entry.delete(0, "end")
            self._title_entry.insert(0, "e.g. Deep work session")
            self._title_entry.configure(text_color="#555555")
            self._title_ph_active = True
        self._on_title_key()  # refresh ADD button state

    def _on_title_key(self) -> None:
        """Enable/disable ADD button based on whether real text exists."""
        real_text = not self._title_ph_active and bool(self._title_entry.get().strip())
        if real_text:
            self._add_btn.configure(
                state="normal",
                fg_color=AMBER,
                hover_color="#f0d060",
                text_color="#0a0a0a",
            )
        else:
            self._add_btn.configure(
                state="disabled",
                fg_color="#1e1e1e",
                hover_color="#1e1e1e",
                text_color=TEXT_DIM,
            )

    def _entry_focus_in(
        self, entry: ctk.CTkEntry, placeholder: str, active_color: str, flag_attr: str
    ) -> None:
        if getattr(self, flag_attr):
            entry.delete(0, "end")
            entry.configure(text_color=active_color)
            setattr(self, flag_attr, False)

    def _entry_focus_out(
        self,
        entry: ctk.CTkEntry,
        placeholder: str,
        dim_color: str,
        flag_attr: str,
        fmt: bool = False,
    ) -> None:
        raw = entry.get().strip()
        if not raw:
            entry.delete(0, "end")
            entry.insert(0, placeholder)
            entry.configure(text_color=dim_color)
            setattr(self, flag_attr, True)
        elif fmt:
            # Run smart time format on the raw value
            formatted = self._format_time_str(raw)
            if formatted:
                entry.delete(0, "end")
                entry.insert(0, formatted)

    def refresh(self) -> None:
        for child in self._timeline_scroll.winfo_children():
            child.destroy()

        tasks = sorted(
            self._dm.get_tasks_for_date(self._date_iso),
            key=lambda t: t.get("start_time", ""),
        )
        self._timeline_subtitle.configure(text=self._date_iso)

        if not tasks:
            self._render_empty_state()
            return

        for idx, task in enumerate(tasks):
            self._render_timeline_task(task, is_first=idx == 0, is_last=idx == len(tasks) - 1)

    def _render_empty_state(self) -> None:
        frame = ctk.CTkFrame(self._timeline_scroll, fg_color="transparent")
        frame.pack(expand=True, pady=40)

        ctk.CTkLabel(
            frame,
            text="NO BLOCKS SCHEDULED",
            font=("Courier", 14, "bold"),
            text_color=TEXT_DIM,
        ).pack()
        ctk.CTkLabel(
            frame,
            text="describe your day above  or  add one manually",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
        ).pack(pady=(6, 0))

    def _render_timeline_task(self, task: dict, is_first: bool, is_last: bool) -> None:
        status = task.get("status", "pending")

        capsule_bg = {
            "pending": BG_CAPSULE_PENDING,
            "completed": BG_CAPSULE_DONE,
            "failed": BG_CAPSULE_FAILED,
        }.get(status, BG_CAPSULE_PENDING)

        accent = {
            "pending": AMBER,
            "completed": GREEN,
            "failed": RED,
        }.get(status, AMBER)

        title_color = {
            "pending": TEXT_WARM,
            "completed": "#6a8a72",
            "failed": "#8a5a5a",
        }.get(status, TEXT_WARM)

        # ── Outer row: fixed height, pure pack layout ──────────────────
        ROW_H = 52
        outer = ctk.CTkFrame(self._timeline_scroll, fg_color="transparent", height=ROW_H)
        outer.pack(fill="x", padx=10, pady=1)
        outer.pack_propagate(False)  # ← key: never expand beyond ROW_H

        # Time stamp (left, fixed width)
        ctk.CTkLabel(
            outer,
            text=task.get("start_time", "--:--"),
            font=("Menlo", 10),
            text_color=AMBER if status == "pending" else TEXT_DIM,
            width=44,
            anchor="center",
        ).pack(side="left", padx=(0, 4))

        # Rail dot (tiny accent square, vertically centered)
        dot_col = ctk.CTkFrame(outer, fg_color="transparent", width=14)
        dot_col.pack(side="left", fill="y")
        dot_col.pack_propagate(False)
        ctk.CTkFrame(dot_col, fg_color=accent, width=7, height=7, corner_radius=0).place(
            relx=0.5, rely=0.5, anchor="center"
        )

        # Vertical connector lines (painted on the dot column via place)
        if not is_first:
            ctk.CTkFrame(dot_col, fg_color=BORDER_SOFT, width=1, height=26).place(
                relx=0.5, y=0, anchor="n"
            )
        if not is_last:
            ctk.CTkFrame(dot_col, fg_color=BORDER_SOFT, width=1, height=26).place(
                relx=0.5, rely=1.0, anchor="s"
            )

        # Capsule: accent stripe + content
        capsule_wrapper = ctk.CTkFrame(outer, fg_color="transparent")
        capsule_wrapper.pack(side="left", fill="both", expand=True, pady=2)

        ctk.CTkFrame(capsule_wrapper, fg_color=accent, width=3, corner_radius=0).pack(
            side="left", fill="y"
        )

        capsule = ctk.CTkFrame(
            capsule_wrapper, fg_color=capsule_bg, corner_radius=0,
            border_width=1, border_color=BORDER,
        )
        capsule.pack(side="left", fill="both", expand=True)

        # Title
        ctk.CTkLabel(
            capsule,
            text=task.get("title", "Untitled"),
            font=("Courier", 11, "bold"),
            text_color=title_color,
            anchor="w",
        ).pack(anchor="w", padx=10, pady=(6, 0))

        # Details sub-line
        details = task.get("details", "").strip() or "focus block"
        ctk.CTkLabel(
            capsule,
            text=f"{task.get('start_time', '--:--')}–{task.get('end_time', '--:--')}  /  {details}",
            font=("Menlo", 9),
            text_color=TEXT_DIM,
            anchor="w",
        ).pack(anchor="w", padx=10, pady=(0, 4))

        # Action buttons (pending tasks only, current day)
        if status == "pending" and self._is_current_day():
            btn_col = ctk.CTkFrame(capsule, fg_color="transparent")
            btn_col.place(relx=1.0, rely=0.5, anchor="e", x=-6)

            ctk.CTkButton(
                btn_col, text="✓", width=26, height=24, corner_radius=0,
                font=("Menlo", 10, "bold"),
                fg_color=GREEN_DARK, hover_color="#234a30", text_color=GREEN,
                command=lambda tid=task["id"]: self._complete_task(tid),
            ).pack(side="left", padx=(0, 2))

            ctk.CTkButton(
                btn_col, text="✕", width=26, height=24, corner_radius=0,
                font=("Menlo", 10, "bold"),
                fg_color=RED_DARK, hover_color="#602020", text_color=RED,
                command=lambda tid=task["id"]: self._fail_task(tid),
            ).pack(side="left", padx=(0, 2))

            ctk.CTkButton(
                btn_col, text="🗑", width=26, height=24, corner_radius=0,
                font=("Menlo", 10),
                fg_color="#1e1e1e", hover_color="#2a2a2a", text_color=TEXT_DIM,
                command=lambda tid=task["id"]: self._delete_task(tid),
            ).pack(side="left")


    def _on_nlp_focus_in(self, _event) -> None:
        if self._nlp_placeholder_visible:
            self._nlp_input.delete("1.0", "end")
            self._nlp_input.configure(text_color=TEXT_WARM)
            self._nlp_placeholder_visible = False

    def _on_nlp_focus_out(self, _event) -> None:
        if self._get_nlp_text() == "":
            self._nlp_input.delete("1.0", "end")
            self._nlp_input.insert("1.0", NLP_PLACEHOLDER)
            self._nlp_input.configure(text_color=TEXT_DIM)
            self._nlp_placeholder_visible = True

    def _get_nlp_text(self) -> str:
        value = self._nlp_input.get("1.0", "end").strip()
        if self._nlp_placeholder_visible or value == NLP_PLACEHOLDER:
            return ""
        return value

    def _clear_nlp_text(self) -> None:
        self._nlp_input.delete("1.0", "end")
        self._nlp_input.insert("1.0", NLP_PLACEHOLDER)
        self._nlp_input.configure(text_color=TEXT_DIM)
        self._nlp_placeholder_visible = True

    def _generate_ai_schedule(self) -> None:
        user_text = self._get_nlp_text().strip()
        if not user_text:
            self._form_error.configure(text="describe your day first")
            return
        if not self._dm.api_key:
            self._form_error.configure(text="openai key missing — configure in settings")
            return

        self._nlp_btn.configure(text="PARSING...", state="disabled")
        self._form_error.configure(text="")

        import threading

        def worker() -> None:
            try:
                from src.nlp_service import parse_schedule_from_text

                tasks, err = parse_schedule_from_text(self._dm.api_key, user_text)
                self.after(0, lambda: self._on_nlp_complete(tasks, err))
            except Exception as exc:  # pragma: no cover
                self.after(0, lambda: self._on_nlp_complete([], f"error: {exc}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_nlp_complete(self, tasks: list[dict], err: str | None) -> None:
        self._nlp_btn.configure(text="GENERATE", state="normal")
        if err:
            self._form_error.configure(text=err)
            return

        added = 0
        for task in tasks:
            title = str(task.get("title", "")).strip()
            start = str(task.get("time", "")).strip()
            if not title or not self._valid_time(start):
                continue
            end = self._add_one_hour(start)
            self._dm.add_task(title, start, end, task_date=self._date_iso, details="AI generated")
            added += 1

        if added == 0:
            self._form_error.configure(text="no valid tasks found in AI output")
            return

        self._dm.save()
        self._clear_nlp_text()
        self.refresh()
        if self._on_data_changed:
            self._on_data_changed()

    def _add_task(self) -> None:
        title = "" if self._title_ph_active else self._title_entry.get().strip()
        start = "" if self._start_ph_active else self._start_entry.get().strip()
        end   = "" if self._end_ph_active   else self._end_entry.get().strip()

        # Auto-format times before validation
        if start:
            start = self._format_time_str(start) or start
        if end:
            end = self._format_time_str(end) or end

        if not title:
            self._form_error.configure(text="task title is required")
            return
        if not self._valid_time(start) or not self._valid_time(end):
            self._form_error.configure(text="use HH:MM  e.g. 09:00")
            return
        if start >= end:
            self._form_error.configure(text="start must be before end")
            return

        self._dm.add_task(title, start, end, task_date=self._date_iso)
        self._dm.save()
        self._form_error.configure(text="")

        # Reset title entry to placeholder
        self._title_entry.delete(0, "end")
        self._title_entry.insert(0, "e.g. Deep work session")
        self._title_entry.configure(text_color="#555555")
        self._title_ph_active = True

        # Reset time entries to placeholder  
        self._start_entry.delete(0, "end")
        self._start_entry.insert(0, "09:00")
        self._start_entry.configure(text_color="#555555")
        self._start_ph_active = True

        self._end_entry.delete(0, "end")
        self._end_entry.insert(0, "10:00")
        self._end_entry.configure(text_color="#555555")
        self._end_ph_active = True

        self._on_title_key()  # disable ADD button
        self.refresh()
        if self._on_data_changed:
            self._on_data_changed()

    def _complete_task(self, task_id: str) -> None:
        self._dm.mark_task(task_id, "completed")
        self._dm.restore_health(5)
        self._dm.save()
        self.refresh()
        if self._on_data_changed:
            self._on_data_changed()

        tasks = self._dm.get_tasks_for_date(self._date_iso)
        pending = [t for t in tasks if t.get("status") == "pending"]
        if not pending:
            return

        next_task = sorted(pending, key=lambda t: t.get("start_time", ""))[0]
        from src.ui.transition_screen import TransitionScreen

        TransitionScreen(
            self.winfo_toplevel(),
            next_task.get("title", "Next task"),
            duration=self._dm.routine_flow_duration,
        )

    def _fail_task(self, task_id: str) -> None:
        from src.penalty_service import calculate_health_deduction, generate_penalty_string

        self._dm.mark_task(task_id, "failed")
        self._dm.deplete_health(calculate_health_deduction(1))
        self._dm.set_penalty(generate_penalty_string())
        self._dm.save()
        self.refresh()
        if self._on_data_changed:
            self._on_data_changed()
        self._on_task_failed()

    def _delete_task(self, task_id: str) -> None:
        self._dm.delete_task(task_id)
        self._dm.save()
        self.refresh()
        if self._on_data_changed:
            self._on_data_changed()

    def _is_current_day(self) -> bool:
        return self._date_iso == date.today().isoformat()

    @staticmethod
    def _valid_time(value: str) -> bool:
        parts = value.split(":")
        if len(parts) != 2:
            return False
        try:
            h, m = int(parts[0]), int(parts[1])
            return 0 <= h <= 23 and 0 <= m <= 59
        except ValueError:
            return False

    @staticmethod
    def _add_one_hour(value: str) -> str:
        try:
            h, m = int(value[:2]), int(value[3:5])
            h = min(h + 1, 23)
            return f"{h:02d}:{m:02d}"
        except Exception:
            return value

    @staticmethod
    def _format_time_str(raw: str) -> str | None:
        """Parse a loose time string and return HH:MM, or None on failure."""
        raw = raw.strip().replace(".", ":")
        if not raw:
            return None
        try:
            if ":" in raw:
                parts = raw.split(":")
                h = int(parts[0])
                m = int(parts[1]) if len(parts) > 1 and parts[1] else 0
            elif len(raw) <= 2:
                h, m = int(raw), 0
            elif len(raw) == 3:
                h, m = int(raw[0]), int(raw[1:])
            else:
                h, m = int(raw[:2]), int(raw[2:4])
            if 0 <= h <= 23 and 0 <= m <= 59:
                return f"{h:02d}:{m:02d}"
        except ValueError:
            pass
        return None

