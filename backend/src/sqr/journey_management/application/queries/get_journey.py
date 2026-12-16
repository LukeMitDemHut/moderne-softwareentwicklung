"""Get Journey: read a single journey by its identity."""

from dataclasses import dataclass
from uuid import UUID

from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class GetJourney:
    """The intent to read a journey: which journey, and on whose behalf."""

    journey_id: UUID
    actor_id: UUID


class GetJourneyHandler:
    """Returns the requested journey; a miss propagates untouched."""

    def __init__(self, journey_repository: JourneyRepository):
        self._journeys = journey_repository

    def execute(self, command: GetJourney) -> Journey:
        return self._journeys.find_by_id(command.journey_id)
