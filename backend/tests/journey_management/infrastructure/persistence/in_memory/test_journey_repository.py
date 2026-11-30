from datetime import date

import pytest

from sqr.journey_management.domain.exceptions import JourneyNotFound
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

TODAY = date(2026, 11, 26)

def test_saving_a_journey_makes_it_findable_by_id():
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        today=TODAY,
    )

    repo.save(journey)

    assert repo.find_by_id(journey.id) == journey

def test_journey_not_found_by_id():
    repo = InMemoryJourneyRepository()
    with pytest.raises(JourneyNotFound):
        repo.find_by_id("non-existent-id")