"""
data_manager.py — Local JSON data access layer for Accountability Pet.

Manages two files:
  - user_data.json : tasks, creature health, history, penalty state
  - config.json    : OpenAI API key, setup flag

All methods operate on in-memory dicts and flush to disk on save().
"""

from __future__ import annotations

import json
import uuid
from datetime import date, datetime
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).parent.parent  # project root
DATA_FILE = BASE_DIR / "user_data.json"
CONFIG_FILE = BASE_DIR / "config.json"

# ---------------------------------------------------------------------------
# Default schemas
# ---------------------------------------------------------------------------

DEFAULT_DATA: dict = {
    "creature": {
        "health": 100,
        "max_health": 100,
    },
    "tasks": [],
    "morning_answered": False,
    "last_date": "",
    "history": [],
    "penalty_active": False,
    "penalty_string": "",
    "morning_rituals": [],
}

DEFAULT_CONFIG: dict = {
    "openai_api_key": "",
    "setup_complete": False,
    "impulse_interception_duration": 15,
    "routine_flow_duration": 60,
    "distraction_keywords": ["youtube", "reddit", "instagram", "twitter", "facebook"],
    "distraction_hp_deduction": 5,
    "use_system_keychain": True,
}


# ---------------------------------------------------------------------------
# DataManager
# ---------------------------------------------------------------------------

class DataManager:
    """Singleton-style manager for all local persistence."""

    def __init__(self) -> None:
        self._data: dict = {}
        self._config: dict = {}
        self.load()

    # ------------------------------------------------------------------
    # Load / Save
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Load both files from disk, seeding defaults if missing."""
        self._data = self._read_json(DATA_FILE, DEFAULT_DATA)
        self._config = self._read_json(CONFIG_FILE, DEFAULT_CONFIG)
        self._maybe_rollover()

    def save(self) -> None:
        """Flush both dicts to disk."""
        self._write_json(DATA_FILE, self._data)
        self._write_json(CONFIG_FILE, self._config)

    # ------------------------------------------------------------------
    # Config helpers
    # ------------------------------------------------------------------

    @property
    def api_key(self) -> str:
        if self.use_system_keychain:
            key = self._read_api_key_from_keychain()
            if key:
                return key
        return self._config.get("openai_api_key", "")

    @api_key.setter
    def api_key(self, value: str) -> None:
        clean = value.strip()
        if self.use_system_keychain and self._write_api_key_to_keychain(clean):
            # Keep plain-text fallback empty when secure storage is available.
            self._config["openai_api_key"] = ""
            return
        self._config["openai_api_key"] = clean

    @property
    def use_system_keychain(self) -> bool:
        return bool(self._config.get("use_system_keychain", True))

    @use_system_keychain.setter
    def use_system_keychain(self, value: bool) -> None:
        self._config["use_system_keychain"] = bool(value)

    @property
    def setup_complete(self) -> bool:
        return bool(self._config.get("setup_complete", False))

    @setup_complete.setter
    def setup_complete(self, value: bool) -> None:
        self._config["setup_complete"] = value

    @property
    def impulse_interception_duration(self) -> int:
        return int(self._config.get("impulse_interception_duration", 15))

    @impulse_interception_duration.setter
    def impulse_interception_duration(self, value: int) -> None:
        self._config["impulse_interception_duration"] = max(5, int(value))

    @property
    def routine_flow_duration(self) -> int:
        return int(self._config.get("routine_flow_duration", 60))

    @routine_flow_duration.setter
    def routine_flow_duration(self, value: int) -> None:
        self._config["routine_flow_duration"] = max(10, int(value))

    @property
    def distraction_keywords(self) -> list[str]:
        return list(self._config.get("distraction_keywords", ["youtube", "reddit", "instagram", "twitter", "facebook"]))

    @distraction_keywords.setter
    def distraction_keywords(self, value: list[str]) -> None:
        self._config["distraction_keywords"] = [k.strip().lower() for k in value if k.strip()]

    @property
    def distraction_hp_deduction(self) -> int:
        return int(self._config.get("distraction_hp_deduction", 5))

    @distraction_hp_deduction.setter
    def distraction_hp_deduction(self, value: int) -> None:
        self._config["distraction_hp_deduction"] = max(1, int(value))

    # ------------------------------------------------------------------
    # Creature helpers
    # ------------------------------------------------------------------

    @property
    def health(self) -> int:
        return int(self._data["creature"]["health"])

    @property
    def max_health(self) -> int:
        return int(self._data["creature"]["max_health"])

    def deplete_health(self, amount: int) -> None:
        """Deduct *amount* HP (floored at 0)."""
        self._data["creature"]["health"] = max(0, self.health - amount)

    def restore_health(self, amount: int) -> None:
        """Restore *amount* HP (capped at max_health)."""
        self._data["creature"]["health"] = min(self.max_health, self.health + amount)

    # ------------------------------------------------------------------
    # Morning question flag
    # ------------------------------------------------------------------

    @property
    def morning_answered(self) -> bool:
        return bool(self._data.get("morning_answered", False))

    @morning_answered.setter
    def morning_answered(self, value: bool) -> None:
        self._data["morning_answered"] = value

    # ------------------------------------------------------------------
    # Morning ritual helpers
    # ------------------------------------------------------------------

    def save_morning_ritual(self, answers: list[str]) -> None:
        """Persist the morning ritual answers for today."""
        today = date.today().isoformat()
        # Remove any existing ritual for today before inserting
        self._data["morning_rituals"] = [
            r for r in self._data.get("morning_rituals", [])
            if r.get("date") != today
        ]
        self._data["morning_rituals"].append({
            "date": today,
            "answers": [str(a) for a in answers],
        })
        self.save()

    def get_morning_ritual(self, date_iso: Optional[str] = None) -> Optional[dict]:
        """Return the morning ritual for *date_iso* (defaults to today), or None."""
        target = date_iso or date.today().isoformat()
        for r in self._data.get("morning_rituals", []):
            if r.get("date") == target:
                return r
        return None

    # ------------------------------------------------------------------
    # Task helpers
    # ------------------------------------------------------------------

    def get_today_tasks(self) -> list[dict]:
        return self.get_tasks_for_date(date.today().isoformat())

    def get_tasks_for_date(self, date_iso: str) -> list[dict]:
        return [t for t in self._data["tasks"] if t.get("date") == date_iso]

    def add_task(
        self,
        title: str,
        start_time: str,
        end_time: str,
        task_date: Optional[str] = None,
        details: str = "",
    ) -> dict:
        task = {
            "id": str(uuid.uuid4()),
            "title": title,
            "details": details.strip(),
            "start_time": start_time,
            "end_time": end_time,
            "status": "pending",
            "date": task_date or date.today().isoformat(),
        }
        self._data["tasks"].append(task)
        return task

    def mark_task(self, task_id: str, status: str) -> Optional[dict]:
        """Set task status to 'completed' or 'failed'. Returns the task or None."""
        for task in self._data["tasks"]:
            if task["id"] == task_id:
                task["status"] = status
                return task
        return None

    def delete_task(self, task_id: str) -> bool:
        before = len(self._data["tasks"])
        self._data["tasks"] = [t for t in self._data["tasks"] if t["id"] != task_id]
        return len(self._data["tasks"]) < before

    def get_active_task(self, at_time: Optional[datetime] = None) -> Optional[dict]:
        """
        Return the current active pending task for today, if any.

        A task is active when start_time <= now < end_time.
        """
        now = at_time or datetime.now()
        now_str = now.strftime("%H:%M")
        tasks = sorted(self.get_today_tasks(), key=lambda t: t.get("start_time", ""))
        for task in tasks:
            if task.get("status") != "pending":
                continue
            start = task.get("start_time", "")
            end = task.get("end_time", "")
            if start and end and start <= now_str < end:
                return task
        return None

    # ------------------------------------------------------------------
    # Penalty helpers
    # ------------------------------------------------------------------

    @property
    def penalty_active(self) -> bool:
        return bool(self._data.get("penalty_active", False))

    @property
    def penalty_string(self) -> str:
        return self._data.get("penalty_string", "")

    def set_penalty(self, penalty_string: str) -> None:
        self._data["penalty_active"] = True
        self._data["penalty_string"] = penalty_string

    def clear_penalty(self) -> None:
        self._data["penalty_active"] = False
        self._data["penalty_string"] = ""

    # ------------------------------------------------------------------
    # History / Rollover
    # ------------------------------------------------------------------

    @property
    def current_streak(self) -> int:
        """Calculate consecutive days (including today if a task is completed) with at least 1 completed task."""
        from datetime import date, timedelta
        
        streak = 0
        # If a task is completed today, count today in the streak.
        today_tasks = self.get_today_tasks()
        if any(t.get("status") == "completed" for t in today_tasks):
            streak += 1

        history = self.get_history()
        history_sorted = sorted(history, key=lambda h: h["date"], reverse=True)
        
        expected_date = date.today() - timedelta(days=1)
        
        for h in history_sorted:
            try:
                h_date = date.fromisoformat(h["date"])
            except ValueError:
                continue
                
            if h_date == expected_date:
                if h.get("completed", 0) > 0:
                    streak += 1
                    expected_date -= timedelta(days=1)
                else:
                    break
            elif h_date < expected_date:
                break # Gap in history breaks the streak
                
        return streak

    def get_history(self) -> list[dict]:
        return self._data.get("history", [])

    def archive_yesterday(self) -> None:
        """Save a summary of yesterday's tasks to history and reset today."""
        yesterday = self._data.get("last_date", "")
        if not yesterday:
            return

        yesterday_tasks = [t for t in self._data["tasks"] if t.get("date") == yesterday]
        total = len(yesterday_tasks)
        completed = sum(1 for t in yesterday_tasks if t["status"] == "completed")

        if total > 0:
            entry = {
                "date": yesterday,
                "total_tasks": total,
                "completed": completed,
                "completion_rate": round(completed / total * 100, 1),
                "creature_health": self.health,
            }
            self._data["history"].append(entry)

        # Remove old tasks (keep only today's)
        today = date.today().isoformat()
        self._data["tasks"] = [t for t in self._data["tasks"] if t.get("date") == today]

    def get_weekly_stats(self) -> list[dict]:
        """Return history for the last 7 calendar days."""
        history = self.get_history()
        history_sorted = sorted(history, key=lambda h: h["date"], reverse=True)
        return history_sorted[:7]

    def get_monthly_stats(self) -> dict:
        """Return aggregated stats for the last 30 days."""
        history = self.get_history()
        from datetime import timedelta
        cutoff = (date.today() - timedelta(days=30)).isoformat()
        recent = [h for h in history if h["date"] >= cutoff]
        if not recent:
            return {"avg_completion_rate": 0.0, "avg_health": 0.0, "days_tracked": 0}
        return {
            "avg_completion_rate": round(
                sum(h["completion_rate"] for h in recent) / len(recent), 1
            ),
            "avg_health": round(
                sum(h["creature_health"] for h in recent) / len(recent), 1
            ),
            "days_tracked": len(recent),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _maybe_rollover(self) -> None:
        """If the app is launched on a new day, archive yesterday and reset flags."""
        today = date.today().isoformat()
        last = self._data.get("last_date", "")
        if last and last != today:
            self.archive_yesterday()
            self._data["morning_answered"] = False
        self._data["last_date"] = today

    @staticmethod
    def _read_json(path: Path, default: dict) -> dict:
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # Merge missing keys from default
                for k, v in default.items():
                    data.setdefault(k, v)
                return data
            except (json.JSONDecodeError, OSError):
                pass
        return dict(default)

    @staticmethod
    def _write_json(path: Path, data: dict) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # Keychain helpers (macOS)
    # ------------------------------------------------------------------

    @staticmethod
    def _read_api_key_from_keychain() -> str:
        try:
            from src.keychain_service import get_api_key

            return get_api_key() or ""
        except Exception:
            return ""

    @staticmethod
    def _write_api_key_to_keychain(api_key: str) -> bool:
        try:
            from src.keychain_service import set_api_key, delete_api_key

            if not api_key:
                delete_api_key()
                return True
            return set_api_key(api_key)
        except Exception:
            return False
