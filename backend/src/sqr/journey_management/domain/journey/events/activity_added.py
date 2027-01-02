from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


@dataclass(frozen=True)
class ActivityAdded(DomainEvent):
    """An activity has been added to a destination."""

    journey_id: UUID
    destination_id: UUID
    activity_id: UUID
    name: str
    description: str
    location: ActivityLocation
    start_datetime: datetime
    end_datetime: datetime
    occurred_at: datetime
