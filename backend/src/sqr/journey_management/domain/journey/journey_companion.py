"""Journey Companion: a journey's member — representing a User by ID, never as an object."""

from dataclasses import dataclass
from uuid import UUID

from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role


@dataclass
class JourneyCompanion:
    """Member of a journey. Identified by its user_id within the journey
    (exactly one member per user, guarded by the Journey aggregate root)."""

    user_id: UUID
    role: Role
    permission: Permission

    def __eq__(self, other: object) -> bool:
        return isinstance(other, JourneyCompanion) and self.user_id == other.user_id

    def __hash__(self) -> int:
        return hash(self.user_id)
