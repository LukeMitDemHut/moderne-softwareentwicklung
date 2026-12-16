"""Get Journey: read a single journey by its identity."""

from dataclasses import dataclass
from uuid import UUID

from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class GetJourney:
    """The intent to read a journey: which journey, and on whose behalf."""

    journey_id: UUID
    actor_id: UUID


class GetJourneyHandler:
    """Authority: only members may read a journey. A miss propagates untouched."""

    def __init__(self, journey_repository: JourneyRepository):
        self._journeys = journey_repository

    def execute(self, command: GetJourney) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        members = {companion.user_id for companion in journey.companions}
        if command.actor_id not in members:
            raise NotPermitted("Only journey members may read a journey")
        return journey
