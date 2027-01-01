from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from sqr.journey_management.domain.journey.activity_location import ActivityLocation


@dataclass
class Activity:
    id: UUID
    name: str
    description: str
    location: ActivityLocation
    start_datetime: datetime
    end_datetime: datetime

    @classmethod
    def create(
        cls,
        name: str,
        description: str,
        location: ActivityLocation,
        start_datetime: datetime,
        end_datetime: datetime,
    ) -> "Activity":
        return cls(
            id=uuid4(),
            name=name,
            description=description,
            location=location,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        )
