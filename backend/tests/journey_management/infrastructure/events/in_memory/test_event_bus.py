import logging
from datetime import UTC, date, datetime
from uuid import UUID

from sqr.journey_management.domain.journey.events.companion_added import CompanionAdded
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated
from sqr.journey_management.infrastructure.events.in_memory.event_bus import (
    InMemoryEventBus,
)

NOW = datetime(2026, 11, 26, 10, 0, tzinfo=UTC)
JOURNEY_ID = UUID("33333333-3333-3333-3333-333333333333")


class RecordingListener:
    def __init__(self) -> None:
        self.received: list[DomainEvent] = []

    def handle(self, event: DomainEvent) -> None:
        self.received.append(event)


def test_publish_delivers_the_event_to_a_subscribed_listener():
    bus = InMemoryEventBus()
    listener = RecordingListener()
    event = JourneyCreated(
        journey_id=JOURNEY_ID,
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        occurred_at=NOW,
    )
    bus.subscribe(JourneyCreated, listener)

    bus.publish(event)

    assert listener.received == [event]


class FailingListener:
    def handle(self, event: DomainEvent) -> None:
        raise RuntimeError("subscriber failed")


def test_publish_logs_a_listener_exception_instead_of_raising(caplog):
    bus = InMemoryEventBus()
    bus.subscribe(JourneyCreated, FailingListener())
    event = JourneyCreated(
        journey_id=JOURNEY_ID,
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        occurred_at=NOW,
    )

    with caplog.at_level(logging.ERROR):
        bus.publish(event)

    assert "subscriber failed" in caplog.text


def test_publish_continues_with_remaining_listeners_after_a_failure():
    bus = InMemoryEventBus()
    listener = RecordingListener()
    event = JourneyCreated(
        journey_id=JOURNEY_ID,
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        occurred_at=NOW,
    )
    bus.subscribe(JourneyCreated, FailingListener())
    bus.subscribe(JourneyCreated, listener)

    bus.publish(event)

    assert listener.received == [event]


def test_publish_delivers_only_to_listeners_subscribed_to_that_event_type():
    bus = InMemoryEventBus()
    journey_created_listener = RecordingListener()
    companion_added_listener = RecordingListener()
    event = JourneyCreated(
        journey_id=JOURNEY_ID,
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        occurred_at=NOW,
    )
    bus.subscribe(JourneyCreated, journey_created_listener)
    bus.subscribe(CompanionAdded, companion_added_listener)

    bus.publish(event)

    assert journey_created_listener.received == [event]
    assert companion_added_listener.received == []
