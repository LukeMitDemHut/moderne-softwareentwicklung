"""Remove Companion: leaving a journey yourself, or removing a member as the owner."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class RemoveCompanion:
    """Leave the journey yourself, or remove a member as the owner."""

    actor_id: UUID
    journey_id: UUID
    companion_user_id: UUID


class RemoveCompanionHandler:
    """Authority: only the owner or the target themselves. Consistency: the aggregate."""

    def __init__(
        self, journey_repository: JourneyRepository, publisher: EventPublisher
    ):
        self._journeys = journey_repository
        self.publisher = publisher

    @publishes_events
    def execute(self, command: RemoveCompanion, now: datetime) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        actor_may_remove = command.actor_id in (
            command.companion_user_id,
            journey.owner.user_id,
        )
        if not actor_may_remove:
            raise NotPermitted(
                "Only the owner or the leaving companion may remove membership"
            )
        journey.remove_companion(user_id=command.companion_user_id, now=now)
        self._journeys.save(journey)
        return journey
