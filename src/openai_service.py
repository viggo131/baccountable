"""
openai_service.py — Calls OpenAI to generate two daily reflection questions.

PRIVACY: Only anonymised metadata is sent (e.g., "4 of 5 tasks completed").
No task titles, schedule data, or personal information is ever transmitted.
"""

from __future__ import annotations

import os
from typing import Optional

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None  # type: ignore

# Default questions used when OpenAI is unreachable or key is missing
FALLBACK_QUESTIONS = [
    "What is the single most important thing you need to accomplish today, and what would make it feel complete?",
    "What habit or pattern held you back yesterday, and what is one concrete action you will take to counteract it today?",
]


def generate_morning_questions(
    api_key: str,
    history_summary: Optional[dict] = None,
) -> list[str]:
    """
    Generate two morning reflection questions via OpenAI.

    Args:
        api_key: The user's OpenAI API key (stored locally).
        history_summary: Anonymised dict with keys:
            - completed (int): tasks completed yesterday
            - total (int): total tasks yesterday
            - creature_health (int): creature HP (0-100)

    Returns:
        List of exactly 2 question strings.
    """
    if not api_key:
        return FALLBACK_QUESTIONS[:]

    # Build anonymised prompt — NO personal data
    if history_summary:
        completed = history_summary.get("completed", 0)
        total = history_summary.get("total", 0)
        health = history_summary.get("creature_health", 100)
        perf_line = (
            f"Yesterday the user completed {completed} out of {total} tasks "
            f"(completion rate: {round(completed/total*100) if total else 0}%). "
            f"Their accountability creature's health is at {health}/100."
        )
    else:
        perf_line = "This is the user's first day using the app."

    prompt = (
        f"{perf_line}\n\n"
        "You are a strict but fair personal accountability coach. "
        "Generate exactly 2 short, probing self-reflection questions to help the user "
        "set their intentions and confront any avoidance patterns for today. "
        "Output ONLY a JSON array of 2 strings and nothing else. "
        'Example: ["Question one?", "Question two?"]'
    )

    try:
        if OpenAI is None:
            raise ImportError("openai package not installed")

        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.8,
        )
        raw = response.choices[0].message.content.strip()

        import json
        questions = json.loads(raw)
        if isinstance(questions, list) and len(questions) >= 2:
            return [str(q) for q in questions[:2]]
    except Exception:
        pass

    return FALLBACK_QUESTIONS[:]
