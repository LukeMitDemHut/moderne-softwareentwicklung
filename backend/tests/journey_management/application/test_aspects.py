from datetime import UTC, date, datetime
from uuid import UUID

import pytest

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated
from sqr.journey_management.domain.journey.journey import Journey

NOW = datetime(2026, 11, 18, 10, 0, tzinfo=UTC)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")


class FakePublisher:
    def __init__(self) -> None:
        self.published: list[DomainEvent] = []

    def publish(self, event: DomainEvent) -> None:
        self.published.append(event)


class FakeHandler:
    def __init__(self, publisher: FakePublisher) -> None:
        self.publisher = publisher

    @publishes_events
    def execute(self) -> Journey:
        return Journey.create(
            title="Lissabon",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 8),
            now=NOW,
            user_id=USER_ID,
        )


class FailingHandler:
    def __init__(self, publisher: FakePublisher) -> None:
        self.publisher = publisher

    @publishes_events
    def execute(self) -> Journey:
        raise RuntimeError("use case failed")


def test_publishes_events_publishes_nothing_when_execute_raises():
    publisher = FakePublisher()
    handler = FailingHandler(publisher)

    with pytest.raises(RuntimeError):
        handler.execute()

    assert publisher.published == []


def test_publishes_events_publishes_result_events_and_returns_the_result():
    publisher = FakePublisher()
    handler = FakeHandler(publisher)

    result = handler.execute()

    assert publisher.published == [
        JourneyCreated(
            journey_id=result.id,
            title="Lissabon",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 8),
            occurred_at=NOW,
        )
    ]
    assert result.events == []
