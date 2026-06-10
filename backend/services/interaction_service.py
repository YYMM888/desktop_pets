"""Interaction event recording and indexed querying."""

import bisect
import time
from datetime import datetime, timezone
from typing import Any

from backend.core.constants import (
    DEFAULT_QUERY_LIMIT,
    EVENT_DEDUP_WINDOW_MS,
    INTERACTIONS_FILE,
    MAX_INTERACTION_RECORDS,
    MAX_QUERY_LIMIT,
)
from backend.core.file_manager import FileManager
from backend.core.logger import get_logger
from backend.models.interaction import (
    InteractionEventCreate,
    InteractionQuery,
    InteractionRecord,
    InteractionStats,
    PaginatedResult,
)

logger = get_logger("interaction_service")


class InteractionService:
    """Manages interaction event recording with in-memory indexing for fast queries."""

    def __init__(self, file_manager: FileManager) -> None:
        self._fm = file_manager
        self._records: list[InteractionRecord] = []
        self._type_index: dict[str, list[int]] = {}
        self._timestamps: list[float] = []
        self._last_id: int = 0
        self._last_event: tuple[str, float] = ("", 0.0)
        self._session_id: str = ""
        self._load_records()

    def _load_records(self) -> None:
        data = self._fm.read_json(INTERACTIONS_FILE)
        if data is None:
            data = {"version": 1, "last_id": 0, "records": []}
            self._fm.write_json(INTERACTIONS_FILE, data)

        if isinstance(data, dict):
            self._last_id = data.get("last_id", 0)
            raw_records = data.get("records", [])
        else:
            self._last_id = 0
            raw_records = []

        for raw in raw_records:
            record = InteractionRecord.model_validate(raw)
            self._records.append(record)
            self._index_record(record)

    def _index_record(self, record: InteractionRecord) -> None:
        idx = len(self._records) - 1 if record not in self._records else self._records.index(record)
        idx = len(self._timestamps)

        if record.event_type not in self._type_index:
            self._type_index[record.event_type] = []
        self._type_index[record.event_type].append(record.id)

        ts = record.timestamp.timestamp() if record.timestamp else 0.0
        self._timestamps.append(ts)

    def record_interaction(self, event: InteractionEventCreate, session_id: str = "") -> InteractionRecord:
        now = time.monotonic() * 1000
        if (
            event.event_type == self._last_event[0]
            and (now - self._last_event[1]) < EVENT_DEDUP_WINDOW_MS
        ):
            existing = self._records[-1] if self._records else None
            if existing and existing.event_type == event.event_type:
                return existing

        self._last_id += 1
        record = InteractionRecord(
            id=self._last_id,
            timestamp=datetime.now(timezone.utc),
            event_type=event.event_type,
            event_subtype=event.event_subtype,
            position=event.position,
            duration_ms=event.duration_ms,
            action_id=event.action_id,
            session_id=session_id or self._session_id,
        )

        self._records.append(record)
        self._add_to_index(record)
        self._last_event = (event.event_type, now)

        if len(self._records) > MAX_INTERACTION_RECORDS:
            self._prune_oldest(len(self._records) - MAX_INTERACTION_RECORDS)

        self._persist()
        return record

    def query_interactions(self, query: InteractionQuery) -> PaginatedResult:
        limit = min(query.limit or DEFAULT_QUERY_LIMIT, MAX_QUERY_LIMIT)
        offset = query.offset or 0

        if query.event_type:
            record_ids = self._type_index.get(query.event_type, [])
            candidates = [r for r in self._records if r.id in set(record_ids)]
        else:
            candidates = self._records

        if query.since:
            since_ts = query.since.timestamp()
            candidates = [r for r in candidates if r.timestamp.timestamp() >= since_ts]

        if query.until:
            until_ts = query.until.timestamp()
            candidates = [r for r in candidates if r.timestamp.timestamp() <= until_ts]

        total = len(candidates)
        page = candidates[offset : offset + limit]

        return PaginatedResult(items=page, total=total, limit=limit, offset=offset)

    def get_stats(self) -> InteractionStats:
        by_type: dict[str, int] = {}
        for event_type, ids in self._type_index.items():
            by_type[event_type] = len(ids)

        last = self._records[-1].timestamp if self._records else None

        return InteractionStats(
            total_count=len(self._records),
            by_type=by_type,
            last_interaction=last,
        )

    def set_session_id(self, session_id: str) -> None:
        self._session_id = session_id

    def _add_to_index(self, record: InteractionRecord) -> None:
        if record.event_type not in self._type_index:
            self._type_index[record.event_type] = []
        self._type_index[record.event_type].append(record.id)
        self._timestamps.append(record.timestamp.timestamp())

    def _prune_oldest(self, count: int) -> None:
        removed = self._records[:count]
        self._records = self._records[count:]
        self._timestamps = self._timestamps[count:]

        self._type_index.clear()
        for record in self._records:
            if record.event_type not in self._type_index:
                self._type_index[record.event_type] = []
            self._type_index[record.event_type].append(record.id)

    def _persist(self) -> None:
        data = {
            "version": 1,
            "last_id": self._last_id,
            "records": [r.model_dump(mode="json") for r in self._records],
        }
        self._fm.write_json(INTERACTIONS_FILE, data)
