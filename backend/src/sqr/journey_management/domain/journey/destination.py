from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID, uuid4

from sqr.journey_management.domain.exceptions import (
    ActivityNotFound,
    InvalidActivityTimeframe,
    InvalidDestinationName,
    InvalidDestinationTimeframe,
)
from sqr.journey_management.domain.journey.activity import Activity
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
    _activities: list[Activity] = field(default_factory=list)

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

    @property
    def activities(self) -> tuple[Activity, ...]:
        """Read-only view of all activities in derived order."""
        return tuple(
            sorted(
                self._activities,
                key=lambda activity: (
                    activity.start_datetime,
                    activity.end_datetime,
                ),
            )
        )

    def validate_activity_timeframe(
        self, start_datetime: datetime, end_datetime: datetime
    ) -> None:
        if (
            start_datetime.date() < self.start_date
            or end_datetime.date() > self.end_date
        ):
            raise InvalidActivityTimeframe(
                "Activity timeframe must lie within the destination timeframe"
            )

    def add_activity(self, activity: Activity) -> None:
        """Adds an activity. Invariant: its timeframe lies within the
        destination timeframe."""
        self.validate_activity_timeframe(
            activity.start_datetime, activity.end_datetime
        )
        self._activities.append(activity)

    def remove_activity(self, activity_id: UUID) -> None:
        activity = next(
            (activity for activity in self._activities if activity.id == activity_id),
            None,
        )
        if activity is None:
            raise ActivityNotFound(f"No activity with id '{activity_id}'")
        self._activities.remove(activity)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Destination) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
