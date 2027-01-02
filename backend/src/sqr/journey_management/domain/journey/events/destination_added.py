from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
)
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


@dataclass(frozen=True)
class DestinationAdded(DomainEvent):
    """A destination has been added to a journey."""

    journey_id: UUID
    destination_id: UUID
    location: DestinationLocation
    name: str
    start_date: date
    end_date: date
    occurred_at: datetime
