"""Add Activity: the intent to add an activity to a destination."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class AddActivity:
    """The intent to add an activity to a destination."""

    actor_id: UUID
    journey_id: UUID
    destination_id: UUID
    name: str
    description: str
    location: ActivityLocation
    start_datetime: datetime
    end_datetime: datetime


class AddActivityHandler:
    """Adds an activity through the Journey aggregate."""

    def __init__(
        self, journey_repository: JourneyRepository, publisher: EventPublisher
    ):
        self._journeys = journey_repository
        self.publisher = publisher

    @publishes_events
    def execute(self, command: AddActivity, now: datetime) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        may_add = any(
            companion.user_id == command.actor_id
            and companion.permission == Permission.WRITE
            for companion in journey.companions
        )
        if not may_add:
            raise NotPermitted(
                "Only journey members with write permission may add activities"
            )
        activity = Activity.create(
            name=command.name,
            description=command.description,
            location=command.location,
            start_datetime=command.start_datetime,
            end_datetime=command.end_datetime,
        )
        journey.add_activity(command.destination_id, activity, now=now)
        self._journeys.save(journey)
        return journey
