from datetime import UTC, date, datetime
from uuid import UUID

import pytest

from sqr.journey_management.domain.exceptions import JourneyNotFound
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(
    2026, 11, 26, 10, 0, tzinfo=UTC
)  # fixed point in time, so the test result never depends on the real clock
USER_ID = UUID("11111111-1111-1111-1111-111111111111")


def test_saving_a_journey_makes_it_findable_by_id():
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    repo.save(journey)

    assert repo.find_by_id(journey.id) == journey


def test_journey_not_found_by_id():
    repo = InMemoryJourneyRepository()
    with pytest.raises(JourneyNotFound):
        repo.find_by_id("non-existent-id")
