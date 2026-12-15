"""Get Journey: read a single journey by its identity."""

from uuid import UUID

from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


class GetJourneyHandler:
    """Returns the journey with the given identity; a miss propagates untouched."""

    def __init__(self, journey_repository: JourneyRepository):
        self._journeys = journey_repository

    def execute(self, journey_id: UUID) -> Journey:
        return self._journeys.find_by_id(journey_id)
