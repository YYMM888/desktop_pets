"""Reminder service for stat-based notifications."""

from datetime import datetime, timezone
import time

from backend.core.constants import REMINDERS_FILE
from backend.core.file_manager import FileManager
from backend.core.logger import get_logger
from backend.models.pet_state import PetState

logger = get_logger("reminder_service")


class Reminder:
    def __init__(self, data: dict) -> None:
        self.id: str = data.get("id", "")
        self.type: str = data.get("type", "")
        self.message: str = data.get("message", "")
        self.trigger_condition: dict = data.get("trigger_condition", {})
        self.cooldown_seconds: int = data.get("cooldown_seconds", 600)
        self.last_triggered: float = 0.0
        self.enabled: bool = data.get("enabled", True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "type": self.type,
            "message": self.message,
            "trigger_condition": self.trigger_condition,
            "cooldown_seconds": self.cooldown_seconds,
            "last_triggered": self.last_triggered,
            "enabled": self.enabled,
        }


class ReminderService:
    """Evaluates stat thresholds and triggers reminders."""

    def __init__(self, file_manager: FileManager) -> None:
        self._fm = file_manager
        self._reminders: list[Reminder] = []
        self._load_reminders()

    def _load_reminders(self) -> None:
        data = self._fm.read_json(REMINDERS_FILE)
        if data is None:
            data = {"version": 1, "reminders": []}
            self._fm.write_json(REMINDERS_FILE, data)

        raw_reminders = data.get("reminders", []) if isinstance(data, dict) else []
        self._reminders = [Reminder(r) for r in raw_reminders]

    def get_reminders(self) -> list[dict]:
        return [r.to_dict() for r in self._reminders]

    def update_reminder(self, reminder_id: str, update: dict) -> dict | None:
        for r in self._reminders:
            if r.id == reminder_id:
                if "enabled" in update:
                    r.enabled = update["enabled"]
                if "message" in update:
                    r.message = update["message"]
                if "cooldown_seconds" in update:
                    r.cooldown_seconds = update["cooldown_seconds"]
                self._persist()
                return r.to_dict()
        return None

    def check_reminders(self, state: PetState) -> list[str]:
        """Check all reminders against current state, return triggered messages."""
        triggered: list[str] = []
        now = time.monotonic()

        for r in self._reminders:
            if not r.enabled:
                continue
            if now - r.last_triggered < r.cooldown_seconds:
                continue

            if self._evaluate_condition(r.trigger_condition, state):
                triggered.append(r.message)
                r.last_triggered = now

        return triggered

    def _evaluate_condition(self, condition: dict, state: PetState) -> bool:
        stat_name = condition.get("stat", "")
        operator = condition.get("operator", "")
        threshold = condition.get("threshold", 0.0)

        stat_value = getattr(state.stats, stat_name, None)
        if stat_value is None:
            return False

        if operator == "gte":
            return stat_value >= threshold
        elif operator == "lte":
            return stat_value <= threshold
        elif operator == "gt":
            return stat_value > threshold
        elif operator == "lt":
            return stat_value < threshold
        return False

    def _persist(self) -> None:
        data = {
            "version": 1,
            "reminders": [r.to_dict() for r in self._reminders],
        }
        self._fm.write_json(REMINDERS_FILE, data)
