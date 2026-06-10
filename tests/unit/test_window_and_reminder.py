"""Unit tests for WindowService and ReminderService."""

import pytest

from backend.services.window_service import WindowService, WindowVisibility
from backend.services.reminder_service import ReminderService
from backend.core.file_manager import FileManager
from backend.models.pet_state import PetState, PetStats


class TestWindowService:
    @pytest.fixture
    def window_service(self) -> WindowService:
        return WindowService()

    def test_initial_state_visible(self, window_service):
        state = window_service.get_state()
        assert state["visibility"] == "visible"

    def test_toggle_hide(self, window_service):
        state = window_service.toggle(visible=False)
        assert state["visibility"] == "hidden"

    def test_toggle_show(self, window_service):
        window_service.toggle(visible=False)
        state = window_service.toggle(visible=True)
        assert state["visibility"] == "visible"

    def test_toggle_no_arg_toggles(self, window_service):
        state = window_service.toggle()
        assert state["visibility"] == "hidden"
        state = window_service.toggle()
        assert state["visibility"] == "visible"

    def test_set_position(self, window_service):
        state = window_service.set_position(200, 300)
        assert state["position_x"] == 200
        assert state["position_y"] == 300

    def test_set_always_on_top(self, window_service):
        state = window_service.set_always_on_top(False)
        assert state["always_on_top"] is False

    def test_already_visible_no_change(self, window_service):
        state = window_service.toggle(visible=True)
        assert state["visibility"] == "visible"

    def test_already_hidden_no_change(self, window_service):
        window_service.toggle(visible=False)
        state = window_service.toggle(visible=False)
        assert state["visibility"] == "hidden"


class TestReminderService:
    @pytest.fixture
    def reminder_service(self, file_manager: FileManager) -> ReminderService:
        import json
        reminders_data = {
            "version": 1,
            "reminders": [
                {
                    "id": "r1",
                    "type": "feed",
                    "message": "Pet is hungry!",
                    "trigger_condition": {"stat": "hunger", "operator": "gte", "threshold": 70.0},
                    "cooldown_seconds": 600,
                    "enabled": True,
                },
                {
                    "id": "r2",
                    "type": "sleep",
                    "message": "Pet is sleepy!",
                    "trigger_condition": {"stat": "energy", "operator": "lte", "threshold": 20.0},
                    "cooldown_seconds": 900,
                    "enabled": True,
                },
                {
                    "id": "r3",
                    "type": "disabled",
                    "message": "Disabled reminder",
                    "trigger_condition": {"stat": "hunger", "operator": "gte", "threshold": 0.0},
                    "cooldown_seconds": 60,
                    "enabled": False,
                },
            ],
        }
        file_manager.write_json("reminders.json", reminders_data)
        return ReminderService(file_manager)

    def test_get_reminders(self, reminder_service):
        reminders = reminder_service.get_reminders()
        assert len(reminders) == 3
        assert reminders[0]["id"] == "r1"

    def test_update_reminder_message(self, reminder_service):
        result = reminder_service.update_reminder("r1", {"message": "Updated!"})
        assert result is not None
        assert result["message"] == "Updated!"

    def test_update_reminder_enabled(self, reminder_service):
        result = reminder_service.update_reminder("r1", {"enabled": False})
        assert result is not None
        assert result["enabled"] is False

    def test_update_nonexistent_reminder(self, reminder_service):
        result = reminder_service.update_reminder("nonexistent", {"message": "x"})
        assert result is None

    def test_check_reminders_hunger_triggered(self, reminder_service):
        state = PetState()
        state.stats.hunger = 80.0
        state.stats.energy = 80.0
        messages = reminder_service.check_reminders(state)
        assert "Pet is hungry!" in messages

    def test_check_reminders_energy_triggered(self, reminder_service):
        state = PetState()
        state.stats.hunger = 20.0
        state.stats.energy = 15.0
        messages = reminder_service.check_reminders(state)
        assert "Pet is sleepy!" in messages

    def test_check_reminders_nothing_triggered(self, reminder_service):
        state = PetState()
        state.stats.hunger = 30.0
        state.stats.energy = 80.0
        messages = reminder_service.check_reminders(state)
        assert len(messages) == 0

    def test_check_reminders_disabled_not_triggered(self, reminder_service):
        state = PetState()
        state.stats.hunger = 80.0
        state.stats.energy = 80.0
        messages = reminder_service.check_reminders(state)
        assert "Disabled reminder" not in messages

    def test_check_reminders_cooldown(self, reminder_service):
        state = PetState()
        state.stats.hunger = 80.0
        state.stats.energy = 80.0

        messages1 = reminder_service.check_reminders(state)
        messages2 = reminder_service.check_reminders(state)

        assert "Pet is hungry!" in messages1
        assert "Pet is hungry!" not in messages2  # on cooldown
