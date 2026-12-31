from datetime import date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.application.queries.get_journey import (
    GetJourney,
    GetJourneyHandler,
)
from sqr.journey_management.domain.exceptions import JourneyNotFound
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")


def test_handler_returns_the_stored_journey():
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        "Lissabon", date(2030, 1, 1), date(2030, 1, 5), NOW, USER_ID
    )
    repo.save(journey)
    handler = GetJourneyHandler(repo)

    found = handler.execute(GetJourney(journey_id=journey.id, actor_id=USER_ID))

    assert found == journey


def test_handler_does_not_swallow_the_miss():
    repo = InMemoryJourneyRepository()
    handler = GetJourneyHandler(repo)

    with pytest.raises(JourneyNotFound):
        handler.execute(GetJourney(journey_id=uuid4(), actor_id=uuid4()))
