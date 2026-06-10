"""Unit tests for InteractionService."""

import time

import pytest

from backend.models.interaction import InteractionEventCreate, InteractionQuery
from backend.services.interaction_service import InteractionService


class TestRecordInteraction:
    def test_record_assigns_id(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="click")
        record = interaction_service.record_interaction(event)
        assert record.id == 1

    def test_record_increments_id(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="click")
        r1 = interaction_service.record_interaction(event)
        time.sleep(0.25)  # exceed dedup window
        r2 = interaction_service.record_interaction(event)
        assert r2.id == r1.id + 1

    def test_record_has_timestamp(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="click")
        record = interaction_service.record_interaction(event)
        assert record.timestamp is not None

    def test_dedup_rapid_same_type(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="click")
        r1 = interaction_service.record_interaction(event)
        r2 = interaction_service.record_interaction(event)
        assert r1.id == r2.id  # deduped

    def test_different_types_not_deduped(self, interaction_service: InteractionService):
        e1 = InteractionEventCreate(event_type="click")
        e2 = InteractionEventCreate(event_type="drag")
        r1 = interaction_service.record_interaction(e1)
        r2 = interaction_service.record_interaction(e2)
        assert r2.id == r1.id + 1

    def test_record_with_position(self, interaction_service: InteractionService):
        from backend.models.interaction import Position
        event = InteractionEventCreate(
            event_type="click", position=Position(x=100, y=200)
        )
        record = interaction_service.record_interaction(event)
        assert record.position is not None
        assert record.position.x == 100

    def test_record_with_action_id(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="action", action_id="feed")
        record = interaction_service.record_interaction(event)
        assert record.action_id == "feed"


class TestQueryInteractions:
    def _populate(self, service: InteractionService, count: int = 10):
        for i in range(count):
            event_type = "click" if i % 2 == 0 else "drag"
            event = InteractionEventCreate(event_type=event_type)
            service.record_interaction(event)
            time.sleep(0.22)  # exceed dedup window

    def test_query_all(self, interaction_service: InteractionService):
        self._populate(interaction_service, 5)
        query = InteractionQuery(limit=50)
        result = interaction_service.query_interactions(query)
        assert result.total == 5

    def test_query_by_type(self, interaction_service: InteractionService):
        self._populate(interaction_service, 6)
        query = InteractionQuery(event_type="click", limit=50)
        result = interaction_service.query_interactions(query)
        assert all(r.event_type == "click" for r in result.items)

    def test_query_pagination(self, interaction_service: InteractionService):
        self._populate(interaction_service, 6)
        query = InteractionQuery(limit=2, offset=0)
        result = interaction_service.query_interactions(query)
        assert len(result.items) == 2
        assert result.total == 6

    def test_query_pagination_offset(self, interaction_service: InteractionService):
        self._populate(interaction_service, 6)
        q1 = InteractionQuery(limit=3, offset=0)
        q2 = InteractionQuery(limit=3, offset=3)
        r1 = interaction_service.query_interactions(q1)
        r2 = interaction_service.query_interactions(q2)
        assert r1.items[0].id != r2.items[0].id

    def test_query_empty(self, interaction_service: InteractionService):
        query = InteractionQuery(event_type="nonexistent")
        result = interaction_service.query_interactions(query)
        assert result.total == 0
        assert len(result.items) == 0


class TestGetStats:
    def test_empty_stats(self, interaction_service: InteractionService):
        stats = interaction_service.get_stats()
        assert stats.total_count == 0
        assert stats.last_interaction is None

    def test_stats_after_interactions(self, interaction_service: InteractionService):
        event = InteractionEventCreate(event_type="click")
        interaction_service.record_interaction(event)
        time.sleep(0.22)
        event2 = InteractionEventCreate(event_type="drag")
        interaction_service.record_interaction(event2)

        stats = interaction_service.get_stats()
        assert stats.total_count == 2
        assert stats.by_type["click"] == 1
        assert stats.by_type["drag"] == 1
        assert stats.last_interaction is not None


class TestPerformance:
    @pytest.mark.performance
    def test_10k_records_query_under_1_second(self, file_manager):
        from datetime import datetime, timezone, timedelta
        from backend.models.interaction import InteractionRecord

        service = InteractionService(file_manager)

        base_time = datetime(2024, 1, 1, tzinfo=timezone.utc)
        for i in range(10000):
            record = InteractionRecord(
                id=i + 1,
                timestamp=base_time + timedelta(seconds=i),
                event_type=f"type_{i % 10}",
                event_subtype=f"sub_{i % 5}",
            )
            service._records.append(record)
            if record.event_type not in service._type_index:
                service._type_index[record.event_type] = []
            service._type_index[record.event_type].append(record.id)
            service._timestamps.append(record.timestamp.timestamp())
        service._last_id = 10000

        start = time.perf_counter()
        query = InteractionQuery(event_type="type_0", limit=50)
        result = service.query_interactions(query)
        elapsed = time.perf_counter() - start

        assert elapsed < 1.0
        assert len(result.items) == 50
        assert result.total == 1000
