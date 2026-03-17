"""
test_data_manager.py — Unit tests for DataManager.
"""

import importlib
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from datetime import date, datetime, timedelta

import pytest


@pytest.fixture
def tmp_dm(tmp_path):
    """Return a DataManager wired to isolated temp files (fresh import each call)."""
    # Force reload so module-level DATA_FILE / CONFIG_FILE can be patched cleanly
    import src.data_manager as dm_mod
    importlib.reload(dm_mod)

    data_path = tmp_path / "user_data.json"
    config_path = tmp_path / "config.json"

    dm_mod.DATA_FILE = data_path
    dm_mod.CONFIG_FILE = config_path

    dm = dm_mod.DataManager()
    yield dm


class TestSchemaDefaults:
    def test_default_health(self, tmp_dm):
        assert tmp_dm.health == 100

    def test_default_max_health(self, tmp_dm):
        assert tmp_dm.max_health == 100

    def test_default_morning_not_answered(self, tmp_dm):
        assert tmp_dm.morning_answered is False

    def test_default_no_penalty(self, tmp_dm):
        assert tmp_dm.penalty_active is False

    def test_default_setup_not_complete(self, tmp_dm):
        assert tmp_dm.setup_complete is False


class TestHealthMechanics:
    def test_deplete_health(self, tmp_dm):
        tmp_dm.deplete_health(10)
        assert tmp_dm.health == 90

    def test_deplete_floors_at_zero(self, tmp_dm):
        tmp_dm.deplete_health(999)
        assert tmp_dm.health == 0

    def test_restore_health(self, tmp_dm):
        tmp_dm.deplete_health(50)   # 100 → 50
        tmp_dm.restore_health(20)   # 50 → 70
        assert tmp_dm.health == 70

    def test_restore_caps_at_max(self, tmp_dm):
        tmp_dm.restore_health(9999)
        assert tmp_dm.health == tmp_dm.max_health


class TestTaskCRUD:
    def test_add_task(self, tmp_dm):
        task = tmp_dm.add_task("Deep Work", "09:00", "10:00")
        assert task["title"] == "Deep Work"
        assert task["status"] == "pending"
        assert task["date"] == date.today().isoformat()

    def test_get_today_tasks(self, tmp_dm):
        # Fresh fixture — no pre-existing tasks
        tmp_dm.add_task("Task A", "08:00", "09:00")
        tmp_dm.add_task("Task B", "10:00", "11:00")
        tasks = tmp_dm.get_today_tasks()
        assert len(tasks) == 2

    def test_get_tasks_for_specific_date(self, tmp_dm):
        today = date.today().isoformat()
        other = (date.today() - timedelta(days=1)).isoformat()

        tmp_dm.add_task("Today Task", "09:00", "10:00", task_date=today)
        tmp_dm.add_task("Past Task", "09:00", "10:00", task_date=other)

        tasks_today = tmp_dm.get_tasks_for_date(today)
        tasks_other = tmp_dm.get_tasks_for_date(other)

        assert len(tasks_today) == 1
        assert tasks_today[0]["title"] == "Today Task"
        assert len(tasks_other) == 1
        assert tasks_other[0]["title"] == "Past Task"

    def test_get_active_task(self, tmp_dm):
        tmp_dm.add_task("Task A", "09:00", "10:00")
        tmp_dm.add_task("Task B", "10:00", "11:00")

        active = tmp_dm.get_active_task(at_time=datetime.combine(date.today(), datetime.min.time()).replace(hour=9, minute=30))
        assert active is not None
        assert active["title"] == "Task A"

    def test_mark_task_completed(self, tmp_dm):
        task = tmp_dm.add_task("Exercise", "07:00", "08:00")
        result = tmp_dm.mark_task(task["id"], "completed")
        assert result["status"] == "completed"

    def test_mark_task_failed(self, tmp_dm):
        task = tmp_dm.add_task("Meditation", "06:00", "06:30")
        result = tmp_dm.mark_task(task["id"], "failed")
        assert result["status"] == "failed"

    def test_mark_nonexistent_task(self, tmp_dm):
        result = tmp_dm.mark_task("nonexistent-id", "completed")
        assert result is None

    def test_delete_task(self, tmp_dm):
        task = tmp_dm.add_task("To Delete", "11:00", "12:00")
        deleted = tmp_dm.delete_task(task["id"])
        assert deleted is True
        # Only the added task existed; after deletion list should be empty
        assert len(tmp_dm.get_today_tasks()) == 0


class TestPersistence:
    def test_save_and_reload(self, tmp_path):
        import importlib
        import src.data_manager as dm_mod

        # First instance
        importlib.reload(dm_mod)
        dm_mod.DATA_FILE = tmp_path / "user_data.json"
        dm_mod.CONFIG_FILE = tmp_path / "config.json"
        dm1 = dm_mod.DataManager()
        dm1.api_key = "sk-test-key"
        dm1.deplete_health(25)
        dm1.add_task("Persist Me", "14:00", "15:00")
        dm1.save()

        # Second instance reads same files
        dm2 = dm_mod.DataManager()
        assert dm2.health == 75
        assert dm2.api_key == "sk-test-key"
        assert any(t["title"] == "Persist Me" for t in dm2.get_today_tasks())


class TestPenalty:
    def test_set_and_clear_penalty(self, tmp_dm):
        tmp_dm.set_penalty("ABCDE12345")
        assert tmp_dm.penalty_active is True
        assert tmp_dm.penalty_string == "ABCDE12345"

        tmp_dm.clear_penalty()
        assert tmp_dm.penalty_active is False
        assert tmp_dm.penalty_string == ""
