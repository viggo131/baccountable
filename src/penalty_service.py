"""
penalty_service.py — Penalty string generation and missed-task detection.
"""

from __future__ import annotations

import secrets
import string
from datetime import datetime


PENALTY_CHARS = string.ascii_letters + string.digits  # [A-Za-z0-9]
PENALTY_LENGTH = 50
HEALTH_DEDUCTION_PER_MISSED = 10


def generate_penalty_string() -> str:
    """Return a cryptographically random 50-character alphanumeric string."""
    return "".join(secrets.choice(PENALTY_CHARS) for _ in range(PENALTY_LENGTH))


def check_missed_tasks(tasks: list[dict]) -> list[dict]:
    """
    Return tasks that are past their end_time and still 'pending'.

    Args:
        tasks: List of task dicts (today's tasks from DataManager).

    Returns:
        Subset of tasks that are overdue and uncompleted.
    """
    now = datetime.now().strftime("%H:%M")
    missed = []
    for task in tasks:
        if task.get("status") == "pending":
            end_time = task.get("end_time", "")
            if end_time and end_time < now:
                missed.append(task)
    return missed


def calculate_health_deduction(missed_count: int) -> int:
    """Return total HP to deduct for *missed_count* missed tasks."""
    return missed_count * HEALTH_DEDUCTION_PER_MISSED
