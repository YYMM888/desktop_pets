"""Centralized JSON file I/O with atomic writes, locking, and corruption recovery."""

import json
import msvcrt
import os
import shutil
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Generator

from backend.core.constants import BACKUPS_DIR, DEFAULTS_DIR, LOCK_TIMEOUT_SECONDS
from backend.core.exceptions import FileCorruptedError, FileNotFoundError_, StateLockError
from backend.core.logger import get_logger

logger = get_logger("file_manager")


class FileManager:
    """Thread-safe JSON file manager with atomic writes and corruption recovery."""

    def __init__(self, data_dir: Path, defaults_dir: Path | None = None) -> None:
        self._data_dir = data_dir
        self._defaults_dir = defaults_dir or DEFAULTS_DIR
        self._backups_dir = data_dir / "backups"
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._backups_dir.mkdir(parents=True, exist_ok=True)
        self._lock_files: dict[str, Any] = {}

    @property
    def data_dir(self) -> Path:
        return self._data_dir

    def resolve_path(self, filename: str) -> Path:
        """Resolve a filename to its full path in the data directory."""
        return self._data_dir / filename

    def read_json(self, filename: str) -> dict | list | None:
        """Read and parse a JSON file. Returns None if file doesn't exist."""
        path = self.resolve_path(filename)
        if not path.exists():
            return None

        content = path.read_text(encoding="utf-8").strip()
        if not content:
            logger.warning("Empty file detected", extra={"data": {"path": str(path)}})
            self._backup_corrupt(path)
            return None

        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            logger.warning(
                "JSON parse failed, backing up corrupt file",
                extra={"data": {"path": str(path), "error": str(e)}},
            )
            self._backup_corrupt(path)
            raise FileCorruptedError(str(path), str(e))

    def write_json(self, filename: str, data: dict | list) -> None:
        """Atomically write data to a JSON file (write-to-tmp-then-rename)."""
        path = self.resolve_path(filename)
        tmp_path = path.with_suffix(".tmp")

        serialized = json.dumps(data, ensure_ascii=False, indent=2)

        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(serialized)
            f.flush()
            os.fsync(f.fileno())

        os.replace(str(tmp_path), str(path))

    def write_json_locked(self, filename: str, data: dict | list) -> None:
        """Write JSON with file-level locking for concurrent access safety."""
        with self._file_lock(filename):
            self.write_json(filename, data)

    def read_json_locked(self, filename: str) -> dict | list | None:
        """Read JSON with file-level locking."""
        with self._file_lock(filename):
            return self.read_json(filename)

    def ensure_defaults(self, filename: str) -> dict | list:
        """Ensure a file exists with default content. Returns the content."""
        path = self.resolve_path(filename)
        if path.exists():
            content = path.read_text(encoding="utf-8").strip()
            if content:
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    self._backup_corrupt(path)

        default_path = self._defaults_dir / filename
        if default_path.exists():
            default_content = default_path.read_text(encoding="utf-8")
            data = json.loads(default_content)
            self.write_json(filename, data)
            logger.info(
                "Restored defaults",
                extra={"data": {"file": filename}},
            )
            return data

        empty: dict = {}
        self.write_json(filename, empty)
        return empty

    def file_exists(self, filename: str) -> bool:
        """Check if a data file exists."""
        return self.resolve_path(filename).exists()

    def delete_file(self, filename: str) -> None:
        """Delete a data file if it exists."""
        path = self.resolve_path(filename)
        if path.exists():
            path.unlink()

    def _backup_corrupt(self, path: Path) -> None:
        """Move a corrupt file to the backups directory with a timestamp."""
        if not path.exists():
            return
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H-%M-%S")
        backup_name = f"{path.stem}_{timestamp}{path.suffix}.bak"
        backup_path = self._backups_dir / backup_name
        shutil.move(str(path), str(backup_path))
        logger.info(
            "Backed up corrupt file",
            extra={"data": {"original": str(path), "backup": str(backup_path)}},
        )

    @contextmanager
    def _file_lock(self, filename: str) -> Generator[None, None, None]:
        """Acquire a file-level lock using msvcrt (Windows)."""
        lock_path = self.resolve_path(filename + ".lock")
        lock_path.parent.mkdir(parents=True, exist_ok=True)

        lock_file = open(lock_path, "w", encoding="utf-8")
        deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS

        while True:
            try:
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except (OSError, IOError):
                if time.monotonic() >= deadline:
                    lock_file.close()
                    raise StateLockError(str(self.resolve_path(filename)))
                time.sleep(0.01)

        try:
            yield
        finally:
            try:
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            except (OSError, IOError):
                pass
            lock_file.close()
