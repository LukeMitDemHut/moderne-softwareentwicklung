"""Remove Activity: the intent to remove an activity from a journey."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class RemoveActivity:
    """The intent to remove an activity from a journey."""

    actor_id: UUID
    journey_id: UUID
    activity_id: UUID


class RemoveActivityHandler:
    """Removes an activity through the Journey aggregate."""

    def __init__(
        self, journey_repository: JourneyRepository, publisher: EventPublisher
    ):
        self._journeys = journey_repository
        self.publisher = publisher

    @publishes_events
    def execute(self, command: RemoveActivity, now: datetime) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        may_remove = any(
            companion.user_id == command.actor_id
            and companion.permission == Permission.WRITE
            for companion in journey.companions
        )
        if not may_remove:
            raise NotPermitted(
                "Only journey members with write permission may remove activities"
            )
        journey.remove_activity(command.activity_id, now=now)
        self._journeys.save(journey)
        return journey
