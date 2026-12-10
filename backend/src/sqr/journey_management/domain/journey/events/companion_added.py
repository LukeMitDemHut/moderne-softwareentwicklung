from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)  # frozen: cannot be changed afterwards, like a Java record
class CompanionAdded:
    """A user has become a companion of a journey."""

    journey_id: UUID
    companion_user_id: UUID
    role: str
    permission: str
    occurred_at: datetime
