"""Window visibility state machine."""

from enum import Enum

from backend.core.logger import get_logger

logger = get_logger("window_service")


class WindowVisibility(str, Enum):
    VISIBLE = "visible"
    HIDDEN = "hidden"
    TRANSITIONING_SHOW = "transitioning_show"
    TRANSITIONING_HIDE = "transitioning_hide"


class WindowState:
    def __init__(self) -> None:
        self.visibility: WindowVisibility = WindowVisibility.VISIBLE
        self.always_on_top: bool = True
        self.position_x: int = 100
        self.position_y: int = 100

    def to_dict(self) -> dict:
        return {
            "visibility": self.visibility.value,
            "always_on_top": self.always_on_top,
            "position_x": self.position_x,
            "position_y": self.position_y,
        }


class WindowService:
    """Manages window visibility state machine to prevent toggle race conditions."""

    def __init__(self) -> None:
        self._state = WindowState()

    def get_state(self) -> dict:
        return self._state.to_dict()

    def toggle(self, visible: bool | None = None) -> dict:
        if self._state.visibility in (
            WindowVisibility.TRANSITIONING_SHOW,
            WindowVisibility.TRANSITIONING_HIDE,
        ):
            return self._state.to_dict()

        if visible is None:
            visible = self._state.visibility == WindowVisibility.HIDDEN

        if visible and self._state.visibility == WindowVisibility.HIDDEN:
            self._state.visibility = WindowVisibility.TRANSITIONING_SHOW
            self._state.visibility = WindowVisibility.VISIBLE
        elif not visible and self._state.visibility == WindowVisibility.VISIBLE:
            self._state.visibility = WindowVisibility.TRANSITIONING_HIDE
            self._state.visibility = WindowVisibility.HIDDEN

        return self._state.to_dict()

    def set_position(self, x: int, y: int) -> dict:
        self._state.position_x = x
        self._state.position_y = y
        return self._state.to_dict()

    def set_always_on_top(self, value: bool) -> dict:
        self._state.always_on_top = value
        return self._state.to_dict()

    def complete_transition(self) -> dict:
        if self._state.visibility == WindowVisibility.TRANSITIONING_SHOW:
            self._state.visibility = WindowVisibility.VISIBLE
        elif self._state.visibility == WindowVisibility.TRANSITIONING_HIDE:
            self._state.visibility = WindowVisibility.HIDDEN
        return self._state.to_dict()
