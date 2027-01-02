from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


@dataclass(frozen=True)
class ActivityRemoved(DomainEvent):
    """An activity has been removed from a destination."""

    journey_id: UUID
    activity_id: UUID
    destination_id: UUID
    name: str
    occurred_at: datetime
