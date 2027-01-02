from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from sqr.journey_management.domain.exceptions import (
    InvalidActivityDescription,
    InvalidActivityName,
    InvalidActivityTimeframe,
)
from sqr.journey_management.domain.journey.activity_location import ActivityLocation


@dataclass(eq=False)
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
        name = name.strip()
        if not name:
            raise InvalidActivityName("Name must not be empty")
        if len(description) > 1000:
            raise InvalidActivityDescription(
                "Description must not exceed 1000 characters"
            )
        if start_datetime > end_datetime:
            raise InvalidActivityTimeframe(
                "Start must not be after end"
            )
        return cls(
            id=uuid4(),
            name=name,
            description=description,
            location=location,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        )

    def change_details(
        self,
        name: str,
        description: str,
        location: ActivityLocation,
        start_datetime: datetime,
        end_datetime: datetime,
    ) -> None:
        self.name = name
        self.description = description
        self.location = location
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Activity) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
