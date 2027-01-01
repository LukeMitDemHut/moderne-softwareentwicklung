from copy import deepcopy
from uuid import UUID

from sqr.journey_management.domain.exceptions import JourneyNotFound
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


class InMemoryJourneyRepository(JourneyRepository):
    """Persistence-agnostic journey store (in-memory, e.g. for tests).

    State-based semantics like every storage-backed adapter: save commits a
    snapshot of the aggregate's state; find_by_id materializes a fresh object
    from it. Mutating a loaded journey changes nothing until it is saved again.
    """

    def __init__(self) -> None:
        self._journeys: dict[UUID, Journey] = {}

    def save(self, journey: Journey) -> None:
        """Commits the aggregate's current state, keyed by its identity."""
        journey_to_save = deepcopy(journey)
        journey_to_save.events.clear()
        self._journeys[journey.id] = journey_to_save

    def find_by_id(self, journey_id: UUID) -> Journey:
        """Materializes a fresh journey from the stored state, or raises loudly."""
        journey = self._journeys.get(journey_id)
        if journey is None:
            raise JourneyNotFound(f"No journey found with id '{journey_id}'")
        return deepcopy(journey)
