"""Custom exception hierarchy for the desktop pets application."""


class DesktopPetError(Exception):
    """Base exception for all application errors."""

    def __init__(self, message: str, detail: str | None = None) -> None:
        super().__init__(message)
        self.detail = detail


class FileCorruptedError(DesktopPetError):
    """Raised when a JSON file cannot be parsed."""

    def __init__(self, path: str, original_error: str) -> None:
        super().__init__(
            f"File corrupted: {path}",
            detail=original_error,
        )
        self.path = path


class FileNotFoundError_(DesktopPetError):
    """Raised when a required file does not exist."""

    def __init__(self, path: str) -> None:
        super().__init__(f"File not found: {path}")
        self.path = path


class StateLockError(DesktopPetError):
    """Raised when a file lock cannot be acquired."""

    def __init__(self, path: str) -> None:
        super().__init__(f"Cannot acquire lock for: {path}")
        self.path = path


class CooldownActiveError(DesktopPetError):
    """Raised when an action is still on cooldown."""

    def __init__(self, action_id: str, remaining_seconds: float) -> None:
        super().__init__(
            f"Action '{action_id}' on cooldown, {remaining_seconds:.1f}s remaining"
        )
        self.action_id = action_id
        self.remaining_seconds = remaining_seconds


class InvalidStateTransitionError(DesktopPetError):
    """Raised when a behavior transition is not allowed."""

    def __init__(self, from_state: str, to_state: str) -> None:
        super().__init__(f"Cannot transition from '{from_state}' to '{to_state}'")
        self.from_state = from_state
        self.to_state = to_state


class ShutdownInProgressError(DesktopPetError):
    """Raised when the application is shutting down."""

    def __init__(self) -> None:
        super().__init__("Application is shutting down")
