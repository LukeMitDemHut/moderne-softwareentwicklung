from dataclasses import dataclass
from datetime import date
from uuid import UUID, uuid4

from sqr.journey_management.domain.exceptions import (
    InvalidDestinationName,
    InvalidDestinationTimeframe,
)
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
)


@dataclass
class Destination:
    id: UUID
    name: str
    location: DestinationLocation
    start_date: date
    end_date: date

    @classmethod
    def create(
        cls,
        name: str,
        location: DestinationLocation,
        start_date: date,
        end_date: date,
    ) -> "Destination":
        name = name.strip()
        if not name:
            raise InvalidDestinationName("Name must not be empty")
        if start_date > end_date:
            raise InvalidDestinationTimeframe(
                "Start date must not be after end date"
            )
        return cls(
            id=uuid4(),
            name=name,
            location=location,
            start_date=start_date,
            end_date=end_date,
        )
