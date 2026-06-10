"""Structured JSON line logging with daily rotation."""

import json
import logging
import os
from datetime import datetime, timezone
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from backend.core.constants import LOGS_DIR, LOG_RETENTION_DAYS


class JsonLineFormatter(logging.Formatter):
    """Format log records as single JSON lines."""

    def format(self, record: logging.LogRecord) -> str:
        entry: dict = {
            "ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "module": record.module,
            "msg": record.getMessage(),
        }
        if hasattr(record, "data") and record.data:  # type: ignore[attr-defined]
            entry["data"] = record.data  # type: ignore[attr-defined]
        if record.exc_info and record.exc_info[1]:
            entry["error"] = str(record.exc_info[1])
        return json.dumps(entry, ensure_ascii=False)


def setup_logging(log_dir: Path | None = None, level: int = logging.INFO) -> None:
    """Configure application logging with JSON line format and daily rotation."""
    log_path = log_dir or LOGS_DIR
    log_path.mkdir(parents=True, exist_ok=True)

    log_file = log_path / f"app_{datetime.now().strftime('%Y-%m-%d')}.jsonl"

    root_logger = logging.getLogger("desktop_pet")
    root_logger.setLevel(level)

    if root_logger.handlers:
        return

    file_handler = TimedRotatingFileHandler(
        filename=str(log_file),
        when="midnight",
        interval=1,
        backupCount=LOG_RETENTION_DAYS,
        encoding="utf-8",
    )
    file_handler.setFormatter(JsonLineFormatter())
    file_handler.suffix = "%Y-%m-%d.jsonl"

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(
        logging.Formatter("%(levelname)s [%(module)s] %(message)s")
    )

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)


def get_logger(name: str) -> logging.Logger:
    """Get a named logger under the application namespace."""
    return logging.getLogger(f"desktop_pet.{name}")
