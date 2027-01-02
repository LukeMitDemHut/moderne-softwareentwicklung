from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


@dataclass(frozen=True)
class ActivityDetailsChanged(DomainEvent):
    """An activity's details have been changed."""

    journey_id: UUID
    activity_id: UUID
    previous_destination_id: UUID
    destination_id: UUID
    name: str
    description: str
    location: ActivityLocation
    start_datetime: datetime
    end_datetime: datetime
    occurred_at: datetime
