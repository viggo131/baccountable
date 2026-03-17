"""
morning_task_service.py — Extracts a primary task from morning ritual Q1.

Given the user's answer to "What is the single most important thing you need
to accomplish today?", this service does two things:

  1. Distils the answer into a clean task title.
  2. Determines whether the goal is too large for a single task block and,
     if so, proposes a set of concrete subtasks.

When no API key is available the fallback trims the raw answer to 80 chars
and returns it directly — no network call is made.
"""

from __future__ import annotations

import json

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

# ---------------------------------------------------------------------------
# System prompt
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = (
    "You are a productivity coach assistant. "
    "Given the user's answer to their morning intention question, produce a JSON object with:\n"
    '  "task_title": a concise action-oriented task title (max 80 chars) extracted from their answer,\n'
    '  "too_complex": true if this is a multi-step goal that would benefit from being broken into '
    "sub-tasks (e.g. involves research, writing AND review, or multiple deliverables), false otherwise,\n"
    '  "subtasks": if too_complex is true, an array of 2-4 concrete subtask title strings; '
    "empty array otherwise.\n"
    "Output ONLY the JSON object and nothing else."
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def analyse_morning_ritual(
    api_key: str,
    q1_answer: str,
    q2_answer: str = "",
) -> dict:
    """
    Extract the primary task from morning ritual Q1.

    Args:
        api_key:    User's OpenAI API key (stored locally).
        q1_answer:  Answer to Q1 — "most important thing today".
        q2_answer:  Answer to Q2 — included for context but not primary.

    Returns a dict with keys:
        task_title  (str)        — suggested task title
        too_complex (bool)       — True if AI suggests a breakdown
        subtasks    (list[str])  — breakdown items when too_complex is True
        error       (str|None)   — human-readable error, or None on success
    """
    # ── No API key: use raw answer directly ──────────────────────────────
    if not api_key or OpenAI is None:
        return _fallback(q1_answer)

    # ── Build user message ────────────────────────────────────────────────
    user_content = f"Morning intention (Q1): {q1_answer.strip()}"
    if q2_answer.strip():
        user_content += f"\nHabit / counteraction (Q2): {q2_answer.strip()}"

    # ── Call OpenAI ───────────────────────────────────────────────────────
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": user_content},
            ],
            max_tokens=300,
            temperature=0.3,
        )
        raw = response.choices[0].message.content.strip()
    except Exception as exc:
        return {**_fallback(q1_answer), "error": f"API error: {exc}"}

    # ── Parse response ────────────────────────────────────────────────────
    try:
        payload = json.loads(raw)
        task_title = str(payload.get("task_title", q1_answer[:80])).strip() or q1_answer[:80]
        too_complex = bool(payload.get("too_complex", False))
        subtasks = [str(s).strip() for s in payload.get("subtasks", []) if str(s).strip()]
        return {
            "task_title": task_title,
            "too_complex": too_complex,
            "subtasks": subtasks,
            "error": None,
        }
    except (json.JSONDecodeError, AttributeError, TypeError) as exc:
        return {**_fallback(q1_answer), "error": f"Parse error: {exc}"}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _fallback(q1_answer: str) -> dict:
    """Return a minimal result using the raw Q1 answer."""
    return {
        "task_title": q1_answer.strip()[:80] or "Today's main task",
        "too_complex": False,
        "subtasks": [],
        "error": None,
    }
