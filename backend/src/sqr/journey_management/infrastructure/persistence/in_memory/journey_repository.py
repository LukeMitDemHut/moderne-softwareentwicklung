from uuid import UUID

from sqr.journey_management.domain.exceptions import JourneyNotFound
from sqr.journey_management.domain.journey.journey import Journey


class InMemoryJourneyRepository:
    """Persistence-agnostic journey store (in-memory, e.g. for tests)."""

    def __init__(self) -> None:
        self._journeys: dict[UUID, Journey] = {}

    def save(self, journey: Journey) -> None:
        self._journeys[journey.id] = journey

    def find_by_id(self, journey_id: UUID) -> Journey:
        journey = self._journeys.get(journey_id)
        if journey is None:
            raise JourneyNotFound(f"No journey found with id '{journey_id}'")
        return journey
