"""
test_penalty_service.py — Unit tests for penalty string generation and detection.
"""

import pytest
from src.penalty_service import (
    generate_penalty_string,
    check_missed_tasks,
    calculate_health_deduction,
    PENALTY_LENGTH,
)


class TestPenaltyString:
    def test_length_is_50(self):
        s = generate_penalty_string()
        assert len(s) == PENALTY_LENGTH == 50

    def test_alphanumeric_only(self):
        s = generate_penalty_string()
        assert s.isalnum(), f"Non-alphanumeric characters found: {s!r}"

    def test_uniqueness(self):
        strings = {generate_penalty_string() for _ in range(100)}
        # With 50 chars from 62-char alphabet, collision probability is astronomically low
        assert len(strings) == 100

    def test_no_special_chars(self):
        import string
        allowed = set(string.ascii_letters + string.digits)
        s = generate_penalty_string()
        assert all(c in allowed for c in s)


class TestMissedTaskDetection:
    def _make_task(self, status, end_time):
        return {
            "id": "test-id",
            "title": "Test",
            "start_time": "08:00",
            "end_time": end_time,
            "status": status,
            "date": "2026-03-03",
        }

    def test_detects_overdue_pending(self):
        tasks = [self._make_task("pending", "00:01")]  # already past
        missed = check_missed_tasks(tasks)
        assert len(missed) == 1

    def test_ignores_completed_tasks(self):
        tasks = [self._make_task("completed", "00:01")]
        missed = check_missed_tasks(tasks)
        assert len(missed) == 0

    def test_ignores_already_failed(self):
        tasks = [self._make_task("failed", "00:01")]
        missed = check_missed_tasks(tasks)
        assert len(missed) == 0

    def test_ignores_future_tasks(self):
        tasks = [self._make_task("pending", "23:59")]  # not yet due
        missed = check_missed_tasks(tasks)
        assert len(missed) == 0


class TestHealthDeduction:
    def test_single_missed_task(self):
        assert calculate_health_deduction(1) == 10

    def test_multiple_missed_tasks(self):
        assert calculate_health_deduction(3) == 30

    def test_zero_missed_tasks(self):
        assert calculate_health_deduction(0) == 0
