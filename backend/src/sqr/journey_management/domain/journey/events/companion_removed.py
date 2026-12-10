from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)  # frozen: cannot be changed afterwards, like a Java record
class CompanionRemoved:
    """A journey companion has been removed."""

    journey_id: UUID
    companion_user_id: UUID
    occurred_at: datetime
