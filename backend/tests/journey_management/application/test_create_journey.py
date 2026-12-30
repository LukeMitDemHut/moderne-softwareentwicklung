from datetime import date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.application.commands.create_journey import (
    CreateJourney,
    CreateJourneyHandler,
)
from sqr.journey_management.domain.exceptions import (
    InvalidJourneyTimeframe,
    JourneyNotFound,
)
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated
from sqr.journey_management.domain.journey.journey import Journey
from fake_publisher import FakePublisher
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")  # stub: the acting user


def test_handler_persists_the_created_journey():
    repo = InMemoryJourneyRepository()
    publisher = FakePublisher()
    handler = CreateJourneyHandler(repo, publisher)

    journey = handler.execute(
        CreateJourney(
            user_id=USER_ID,
            title="Lissabon",
            start_date=date(2030, 1, 1),
            end_date=date(2030, 1, 5),
        ),
        now=NOW,
    )

    assert isinstance(journey, Journey)
    assert repo.find_by_id(journey.id) == journey
    assert journey.owner.user_id == USER_ID
    assert publisher.published == [
        JourneyCreated(
            journey_id=journey.id,
            title="Lissabon",
            start_date=date(2030, 1, 1),
            end_date=date(2030, 1, 5),
            occurred_at=NOW,
        )
    ]
    assert journey.events == []


def test_handler_uses_the_injected_moment():
    repo = InMemoryJourneyRepository()
    publisher = FakePublisher()
    handler = CreateJourneyHandler(repo, publisher)

    journey = handler.execute(
        CreateJourney(
            user_id=USER_ID,
            title="Lissabon",
            start_date=date(2030, 1, 1),
            end_date=date(2030, 1, 5),
        ),
        now=NOW,
    )

    assert publisher.published == [
        JourneyCreated(
            journey_id=journey.id,
            title="Lissabon",
            start_date=date(2030, 1, 1),
            end_date=date(2030, 1, 5),
            occurred_at=NOW,
        )
    ]


def test_handler_does_not_swallow_domain_errors():
    repo = InMemoryJourneyRepository()
    publisher = FakePublisher()
    handler = CreateJourneyHandler(repo, publisher)
    command = CreateJourney(
        user_id=USER_ID,
        title="Lissabon",
        start_date=date(2026, 1, 1),
        end_date=date(2030, 1, 5),
    )

    with pytest.raises(InvalidJourneyTimeframe):
        handler.execute(command, now=NOW)

    with pytest.raises(JourneyNotFound):
        repo.find_by_id(uuid4())  # nothing else was persisted either

    assert publisher.published == []
