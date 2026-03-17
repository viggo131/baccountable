"""
onboarding_screen.py — First-launch API key setup screen.
"""

from __future__ import annotations

import customtkinter as ctk


# ── Void Terminal Palette ─────────────────────────────────────────────────────
BG_VOID       = "#080808"
BG_CARD       = "#111111"
BORDER        = "#1e1e1e"
BORDER_SOFT   = "#252525"
TEXT_WARM     = "#f0ede8"
TEXT_MUTED    = "#666666"
TEXT_DIM      = "#383838"
AMBER         = "#e8c84a"
AMBER_DARK    = "#6b5a1f"
RED           = "#d63d3d"


class OnboardingScreen(ctk.CTkToplevel):
    """
    Modal window shown when setup_complete is False.
    Prompts the user to enter their OpenAI API key, which is saved locally.
    """

    def __init__(self, parent: ctk.CTk, on_complete: callable) -> None:
        super().__init__(parent)
        self._on_complete = on_complete

        self.title("ACCOUNTABILITY  PET  /  FIRST  LAUNCH")
        self.geometry("520x420")
        self.resizable(False, False)
        self.grab_set()
        self.focus_force()
        self.transient(parent)
        self.protocol("WM_DELETE_WINDOW", lambda: None)

        self._build_ui()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.configure(fg_color=BG_VOID)

        # Amber top rule
        ctk.CTkFrame(self, fg_color=AMBER, height=3, corner_radius=0).pack(fill="x")

        # Creature emoji — intentional warmth against the stark bg
        ctk.CTkLabel(
            self,
            text="🐾",
            font=("Apple Color Emoji", 48),
        ).pack(pady=(28, 4))

        ctk.CTkLabel(
            self,
            text="ACCOUNTABILITY  PET",
            font=("Courier", 20, "bold"),
            text_color=TEXT_WARM,
        ).pack()

        ctk.CTkLabel(
            self,
            text="enter your openai api key to get started\nstored locally — never shared",
            font=("Menlo", 10),
            text_color=TEXT_DIM,
            justify="center",
        ).pack(pady=(10, 6))

        ctk.CTkLabel(
            self,
            text="on macOS saved in your system keychain when available",
            font=("Menlo", 9),
            text_color=TEXT_DIM,
            justify="center",
        ).pack(pady=(0, 20))

        # Amber divider
        ctk.CTkFrame(self, fg_color=AMBER_DARK, height=1, corner_radius=0).pack(
            fill="x", padx=48
        )

        # Key input
        self._key_var = ctk.StringVar()
        self._key_entry = ctk.CTkEntry(
            self,
            textvariable=self._key_var,
            placeholder_text="sk-...",
            width=380,
            height=40,
            show="•",
            font=("Menlo", 12),
            fg_color="#0a0a0a",
            border_color=BORDER_SOFT,
            border_width=1,
            text_color=TEXT_WARM,
            corner_radius=0,
        )
        self._key_entry.pack(pady=(16, 4))

        self._show_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            self,
            text="show key",
            variable=self._show_var,
            command=self._toggle_visibility,
            font=("Menlo", 10),
            text_color=TEXT_MUTED,
            fg_color=AMBER,
            hover_color="#f0d060",
            checkmark_color="#080808",
            corner_radius=0,
        ).pack(pady=(0, 4))

        self._error_label = ctk.CTkLabel(
            self, text="", font=("Menlo", 10), text_color=RED,
        )
        self._error_label.pack(pady=(0, 8))

        ctk.CTkButton(
            self,
            text="SAVE  &  CONTINUE  →",
            command=self._submit,
            width=320,
            height=42,
            font=("Courier", 13, "bold"),
            fg_color=AMBER,
            hover_color="#f0d060",
            text_color="#080808",
            corner_radius=0,
        ).pack(pady=(0, 6))

        ctk.CTkButton(
            self,
            text="skip  (use built-in questions only)",
            command=self._skip,
            width=320,
            height=30,
            font=("Menlo", 10),
            fg_color="transparent",
            hover_color="#111111",
            text_color=TEXT_DIM,
            corner_radius=0,
        ).pack()

    def _toggle_visibility(self) -> None:
        self._key_entry.configure(show="" if self._show_var.get() else "•")

    def _submit(self) -> None:
        key = self._key_var.get().strip()
        if not key.startswith("sk-") or len(key) < 20:
            self._error_label.configure(
                text="key must start with 'sk-' and be at least 20 characters"
            )
            return
        self._error_label.configure(text="")
        self._on_complete(key)
        self.destroy()

    def _skip(self) -> None:
        self._on_complete("")
        self.destroy()
