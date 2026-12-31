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


@dataclass(eq=False)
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

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Destination) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
