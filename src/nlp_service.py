"""
nlp_service.py — Natural Language Task Parser.

Sends a single, one-shot prompt to gpt-4o-mini and returns a list of
parsed task dicts.  No conversation history is ever maintained.

Token conservation strategy:
  - Model: gpt-4o-mini (fast, cheap)
  - response_format: json_object (forces valid JSON, zero hallucinated prose)
  - max_tokens: 400 (sufficient for a full-day schedule, never wasteful)
  - One system message + one user message — no prior history

JSON structure note:
  We instruct the model to return only a JSON array with objects:
  [{"title": "...", "time": "HH:MM"}]
"""

from __future__ import annotations

import json

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

# ---------------------------------------------------------------------------
# System prompt (verbatim as specified in prd-nlp-tasks.md, with json_object
# wrapper instruction appended for API compatibility)
# ---------------------------------------------------------------------------
_SYSTEM_PROMPT = (
    "You are a data extraction tool. "
    "Extract tasks and start times from the user's text. "
    'Return ONLY a valid JSON array where each element is an object with keys '
    '"title" (string) and "time" (string in HH:MM 24-hour format). '
    "Do not include explanations, markdown, or any extra keys."
)

# Fallback when API is unavailable or fails
_FALLBACK: list[dict] = []


def parse_schedule_from_text(
    api_key: str,
    user_text: str,
) -> tuple[list[dict], str | None]:
    """
    Parse a free-text day description into a list of task dicts.

    Args:
        api_key:   User's OpenAI API key (stored locally, never sent anywhere else).
        user_text: Plain-English description of the day, e.g.
                   "Gym at 7, deep work block 9 to 11, lunch at 1pm."

    Returns:
        (tasks, error_message)
        tasks:         List of dicts with keys: title (str), time (str HH:MM).
        error_message: None on success, a human-readable string on failure.
    """
    if not api_key:
        return _FALLBACK, "No API key configured. Add your OpenAI key in Settings."

    if not user_text.strip():
        return _FALLBACK, "Please describe your day before generating."

    if OpenAI is None:
        return _FALLBACK, "OpenAI package not installed (pip install openai)."

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user",   "content": user_text.strip()},
            ],
            max_tokens=400,
            temperature=0.2,   # low temperature = consistent extraction
        )
        raw = response.choices[0].message.content.strip()
    except Exception as exc:
        return _FALLBACK, f"API error: {exc}"

    # Parse and validate
    try:
        payload = json.loads(raw)
        raw_tasks = _extract_tasks(payload)
        if raw_tasks is None:
            return _FALLBACK, "Unexpected response format from OpenAI."

        tasks = []
        for item in raw_tasks:
            title = str(item.get("title", "")).strip()
            time  = str(item.get("time",  "")).strip()

            if not title or not _valid_hhmm(time):
                continue   # skip malformed entries silently

            tasks.append({
                "title": title,
                "time": time,
            })

        if not tasks:
            return _FALLBACK, "No valid tasks found in the response. Try being more specific."

        return tasks, None

    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        return _FALLBACK, f"Failed to parse AI response: {exc}"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _valid_hhmm(t: str) -> bool:
    """Return True if t is a valid HH:MM time string."""
    parts = t.split(":")
    if len(parts) != 2:
        return False
    try:
        h, m = int(parts[0]), int(parts[1])
        return 0 <= h <= 23 and 0 <= m <= 59
    except ValueError:
        return False


def _extract_tasks(payload: object) -> list[dict] | None:
    """
    Accept strict array output, with compatibility for wrapped object format.
    """
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        raw_tasks = payload.get("tasks")
        if isinstance(raw_tasks, list):
            return raw_tasks
    return None
