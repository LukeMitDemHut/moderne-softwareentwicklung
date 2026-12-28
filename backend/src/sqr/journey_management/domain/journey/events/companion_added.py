from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role


@dataclass(frozen=True)  # frozen: cannot be changed afterwards, like a Java record
class CompanionAdded(DomainEvent):
    """A user has become a companion of a journey."""

    journey_id: UUID
    companion_user_id: UUID
    role: Role
    permission: Permission
    occurred_at: datetime
