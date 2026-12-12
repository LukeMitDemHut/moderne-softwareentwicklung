from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


@dataclass(frozen=True)  # frozen: cannot be changed afterwards, like a Java record
class CompanionRemoved(DomainEvent):
    """A journey companion has been removed."""

    journey_id: UUID
    companion_user_id: UUID
    occurred_at: datetime
