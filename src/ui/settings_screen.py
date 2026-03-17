"""
settings_screen.py — User-configurable settings overlay.

Exposes all key app parameters:
  - OpenAI API Key
  - Impulse Interception duration (seconds)
  - Routine Flow countdown duration (seconds)
  - Distraction keywords (comma-separated)
  - Distraction HP deduction per 15s
"""

from __future__ import annotations

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_MODAL      = "#080808"
BG_SECTION    = "#111111"
BG_INPUT      = "#0a0a0a"
BORDER        = "#1e1e1e"
BORDER_SOFT   = "#252525"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
GREEN         = "#3dd68c"
RED           = "#d63d3d"


class SettingsScreen(ctk.CTkToplevel):
    """Non-dismissible settings overlay — saves on Apply."""

    def __init__(self, parent: ctk.CTk, data_manager, on_save: callable = None) -> None:
        super().__init__(parent)
        self._dm = data_manager
        self._on_save = on_save

        self.title("CONFIG")
        self.geometry("560x660")
        self.resizable(False, False)
        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.attributes("-topmost", True)

        self._build_ui()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_MODAL)

        # Amber top rule
        ctk.CTkFrame(self, fg_color=AMBER, height=3, corner_radius=0).pack(fill="x")

        # Header
        hdr = ctk.CTkFrame(self, fg_color="#0d0d0d", corner_radius=0)
        hdr.pack(fill="x")

        ctk.CTkLabel(
            hdr,
            text="CONFIG",
            font=("Courier", 18, "bold"),
            text_color=TEXT_WARM,
        ).pack(side="left", padx=24, pady=16)

        # Scrollable content
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=BG_MODAL, corner_radius=0,
            scrollbar_button_color="#2a2a2a",
            scrollbar_button_hover_color="#3a3a3a",
        )
        scroll.pack(fill="both", expand=True)

        # ── AI Integration ───────────────────────────────────────────
        self._add_section(scroll, "AI  INTEGRATION")
        self._api_var = ctk.StringVar(value=self._dm.api_key)
        self._add_labeled_entry(
            scroll, label="OpenAI API Key", var=self._api_var,
            placeholder="sk-...", show="*",
        )

        self._keychain_var = ctk.BooleanVar(value=self._dm.use_system_keychain)
        ctk.CTkCheckBox(
            scroll,
            text="use macOS Keychain for API key storage",
            variable=self._keychain_var,
            font=("Menlo", 11),
            text_color=TEXT_MUTED,
            fg_color=AMBER,
            hover_color="#f0d060",
            checkmark_color="#080808",
            corner_radius=0,
        ).pack(anchor="w", padx=24, pady=(4, 6))

        # ── Impulse Interception ─────────────────────────────────────
        self._add_section(scroll, "IMPULSE  INTERCEPTION")
        self._impulse_var = ctk.StringVar(value=str(self._dm.impulse_interception_duration))
        self._add_labeled_entry(
            scroll, label="mandatory pause before override  (seconds)",
            var=self._impulse_var, placeholder="15",
        )

        # ── Routine Flow ─────────────────────────────────────────────
        self._add_section(scroll, "CONTINUOUS  ROUTINE  FLOW")
        self._flow_var = ctk.StringVar(value=str(self._dm.routine_flow_duration))
        self._add_labeled_entry(
            scroll, label="transition countdown duration  (seconds)",
            var=self._flow_var, placeholder="60",
        )

        # ── Deep Work Shield ─────────────────────────────────────────
        self._add_section(scroll, "DEEP  WORK  SHIELD")
        self._keywords_var = ctk.StringVar(
            value=", ".join(self._dm.distraction_keywords)
        )
        self._add_labeled_entry(
            scroll, label="distraction keywords  (comma-separated)",
            var=self._keywords_var, placeholder="youtube, reddit, instagram",
        )

        self._hp_var = ctk.StringVar(value=str(self._dm.distraction_hp_deduction))
        self._add_labeled_entry(
            scroll, label="HP deducted per 15s of distraction",
            var=self._hp_var, placeholder="5",
        )

        # ── Status ───────────────────────────────────────────────────
        self._status = ctk.CTkLabel(
            scroll, text="", font=("Menlo", 11), text_color=GREEN,
        )
        self._status.pack(pady=(8, 0))

        # ── Buttons ──────────────────────────────────────────────────
        btn_row = ctk.CTkFrame(scroll, fg_color="transparent")
        btn_row.pack(fill="x", padx=24, pady=(12, 24))

        ctk.CTkButton(
            btn_row,
            text="CANCEL",
            command=self.destroy,
            height=40,
            font=("Courier", 12, "bold"),
            fg_color="#161616",
            hover_color="#1e1e1e",
            text_color=TEXT_DIM,
            corner_radius=0,
        ).pack(side="left", expand=True, fill="x", padx=(0, 6))

        ctk.CTkButton(
            btn_row,
            text="SAVE  SETTINGS",
            command=self._save,
            height=40,
            font=("Courier", 12, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#080808",
            corner_radius=0,
        ).pack(side="left", expand=True, fill="x", padx=(6, 0))

    # ------------------------------------------------------------------
    # Helper builders
    # ------------------------------------------------------------------

    def _add_section(self, parent, title: str) -> None:
        wrapper = ctk.CTkFrame(parent, fg_color="transparent")
        wrapper.pack(fill="x", padx=20, pady=(16, 0))

        ctk.CTkFrame(wrapper, fg_color=AMBER_DARK, height=1, corner_radius=0).pack(fill="x")

        ctk.CTkLabel(
            wrapper,
            text=title,
            font=("Courier", 10, "bold"),
            text_color=TEXT_DIM,
        ).pack(anchor="w", pady=(6, 0))

    def _add_labeled_entry(
        self,
        parent,
        label: str,
        var: ctk.StringVar,
        placeholder: str = "",
        show: str = "",
    ) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(6, 0))

        ctk.CTkLabel(
            row,
            text=label,
            font=("Menlo", 11),
            text_color=TEXT_MUTED,
            anchor="w",
        ).pack(fill="x")

        entry = ctk.CTkEntry(
            row,
            textvariable=var,
            placeholder_text=placeholder,
            show=show,
            height=36,
            font=("Menlo", 12),
            fg_color=BG_INPUT,
            border_color=BORDER_SOFT,
            border_width=1,
            text_color=TEXT_WARM,
            corner_radius=0,
        )
        entry.pack(fill="x", pady=(4, 0))

    # ------------------------------------------------------------------
    # Save
    # ------------------------------------------------------------------

    def _save(self) -> None:
        try:
            self._dm.use_system_keychain = self._keychain_var.get()
            self._dm.api_key = self._api_var.get()

            impulse = int(self._impulse_var.get())
            self._dm.impulse_interception_duration = impulse

            flow = int(self._flow_var.get())
            self._dm.routine_flow_duration = flow

            keywords = [k.strip() for k in self._keywords_var.get().split(",") if k.strip()]
            self._dm.distraction_keywords = keywords

            hp = int(self._hp_var.get())
            self._dm.distraction_hp_deduction = hp

            self._dm.save()
            self._status.configure(text="settings saved", text_color=GREEN)

            if self._on_save:
                self._on_save()

            self.after(800, self.destroy)

        except ValueError:
            self._status.configure(
                text="enter valid numbers for duration / HP fields",
                text_color=RED,
            )
