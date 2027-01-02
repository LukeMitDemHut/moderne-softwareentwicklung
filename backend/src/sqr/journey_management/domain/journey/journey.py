from dataclasses import dataclass, field
from datetime import date, datetime
from itertools import pairwise
from uuid import UUID, uuid4

from sqr.journey_management.domain.exceptions import (
    ActivityNotFound,
    CompanionNotFound,
    DestinationNotFound,
    InvalidDestinationTimeframe,
    InvalidJourneyTimeframe,
    InvalidJourneyTitle,
    OwnerCannotBeRemoved,
    UserAlreadyCompanion,
)
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.events.activity_added import ActivityAdded
from sqr.journey_management.domain.journey.events.activity_details_changed import (
    ActivityDetailsChanged,
)
from sqr.journey_management.domain.journey.events.activity_removed import (
    ActivityRemoved,
)
from sqr.journey_management.domain.journey.events.companion_added import CompanionAdded
from sqr.journey_management.domain.journey.events.companion_removed import (
    CompanionRemoved,
)
from sqr.journey_management.domain.journey.events.destination_added import (
    DestinationAdded,
)
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated
from sqr.journey_management.domain.journey.journey_companion import JourneyCompanion
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role


@dataclass(eq=False)  # entity: equality by identity, not by field values
class Journey:
    id: UUID
    title: str
    start_date: date
    end_date: date
    events: list[DomainEvent] = field(default_factory=list)
    _companions: list[JourneyCompanion] = field(default_factory=list)
    _destinations: list[Destination] = field(default_factory=list)

    @classmethod
    def create(
        cls, title: str, start_date: date, end_date: date, now: datetime, user_id: UUID
    ) -> "Journey":
        today = now.date()
        if start_date <= today:
            raise InvalidJourneyTimeframe("Start date must be in the future")
        if start_date >= end_date:
            raise InvalidJourneyTimeframe("Start date must be before end date")
        title = title.strip()
        if not title:
            raise InvalidJourneyTitle("Title must not be empty")
        journey = cls(
            id=uuid4(),
            title=title,
            start_date=start_date,
            end_date=end_date,
            _companions=[
                JourneyCompanion(
                    user_id=user_id, role=Role.OWNER, permission=Permission.WRITE
                )
            ],
        )
        journey.events.append(
            JourneyCreated(
                journey_id=journey.id,
                title=journey.title,
                start_date=journey.start_date,
                end_date=journey.end_date,
                occurred_at=now,
            )
        )
        return journey

    @property
    def owner(self) -> JourneyCompanion:
        """The member holding the OWNER role — invariant: exactly one exists."""
        return next(
            companion for companion in self._companions if companion.role == Role.OWNER
        )

    @property
    def companions(self) -> tuple[JourneyCompanion, ...]:
        """Read-only view of all members, the owner included."""
        return tuple(self._companions)

    @property
    def destinations(self) -> tuple[Destination, ...]:
        """Read-only view of all destinations in route order."""
        return tuple(self._destinations)

    def add_destination(self, destination: Destination, now: datetime) -> None:
        """Adds a destination. Invariants: timeframe within the journey and
        chronologically ordered non-overlapping timeframes.

        Records DestinationAdded — only when the addition actually happened."""
        if (
            destination.start_date < self.start_date
            or destination.end_date > self.end_date
        ):
            raise InvalidDestinationTimeframe(
                "Destination timeframe must lie within the journey timeframe"
            )
        insert_at = next(
            (
                index
                for index, existing in enumerate(self._destinations)
                if (destination.start_date, destination.end_date)
                < (existing.start_date, existing.end_date)
            ),
            len(self._destinations),
        )
        candidates = [
            *self._destinations[:insert_at],
            destination,
            *self._destinations[insert_at:],
        ]
        for previous, following in pairwise(candidates):
            if previous.end_date > following.start_date:
                raise InvalidDestinationTimeframe(
                    "Destination timeframes must not overlap"
                )
        self._destinations = candidates
        self.events.append(
            DestinationAdded(
                journey_id=self.id,
                destination_id=destination.id,
                location=destination.location,
                name=destination.name,
                start_date=destination.start_date,
                end_date=destination.end_date,
                occurred_at=now,
            )
        )

    def add_activity(
        self, destination_id: UUID, activity: Activity, now: datetime
    ) -> None:
        destination = next(
            (
                destination
                for destination in self._destinations
                if destination.id == destination_id
            ),
            None,
        )
        if destination is None:
            raise DestinationNotFound(f"No destination with id '{destination_id}'")
        destination.add_activity(activity)
        self.events.append(
            ActivityAdded(
                journey_id=self.id,
                destination_id=destination.id,
                activity_id=activity.id,
                name=activity.name,
                description=activity.description,
                location=activity.location,
                start_datetime=activity.start_datetime,
                end_datetime=activity.end_datetime,
                occurred_at=now,
            )
        )

    def change_activity_details(
        self,
        activity_id: UUID,
        destination_id: UUID,
        name: str,
        description: str,
        location: ActivityLocation,
        start_datetime: datetime,
        end_datetime: datetime,
        now: datetime,
    ) -> None:
        current_destination = next(
            (
                destination
                for destination in self._destinations
                if any(activity.id == activity_id for activity in destination.activities)
            ),
            None,
        )
        if current_destination is None:
            raise ActivityNotFound(f"No activity with id '{activity_id}'")
        activity = next(
            activity
            for activity in current_destination.activities
            if activity.id == activity_id
        )
        target_destination = next(
            (
                destination
                for destination in self._destinations
                if destination.id == destination_id
            ),
            None,
        )
        if target_destination is None:
            raise DestinationNotFound(f"No destination with id '{destination_id}'")
        if (
            current_destination.id == target_destination.id
            and activity.name == name
            and activity.description == description
            and activity.location == location
            and activity.start_datetime == start_datetime
            and activity.end_datetime == end_datetime
        ):
            return
        Activity.validate_details(
            name=name,
            description=description,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        )
        target_destination.validate_activity_timeframe(
            start_datetime, end_datetime
        )
        activity.change_details(
            name=name,
            description=description,
            location=location,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        )
        if current_destination.id != target_destination.id:
            target_destination.add_activity(activity)
            current_destination.remove_activity(activity.id)
        self.events.append(
            ActivityDetailsChanged(
                journey_id=self.id,
                activity_id=activity.id,
                previous_destination_id=current_destination.id,
                destination_id=target_destination.id,
                name=activity.name,
                description=activity.description,
                location=activity.location,
                start_datetime=activity.start_datetime,
                end_datetime=activity.end_datetime,
                occurred_at=now,
            )
        )

    def remove_activity(self, activity_id: UUID, now: datetime) -> None:
        current_destination = next(
            (
                destination
                for destination in self._destinations
                if any(activity.id == activity_id for activity in destination.activities)
            ),
            None,
        )
        if current_destination is None:
            raise ActivityNotFound(f"No activity with id '{activity_id}'")
        activity = next(
            activity
            for activity in current_destination.activities
            if activity.id == activity_id
        )
        current_destination.remove_activity(activity_id)
        self.events.append(
            ActivityRemoved(
                journey_id=self.id,
                activity_id=activity.id,
                destination_id=current_destination.id,
                name=activity.name,
                occurred_at=now,
            )
        )

    def share_journey(
        self,
        user_id: UUID,
        now: datetime,
        role: Role = Role.COMPANION,
        permission: Permission = Permission.READ,
    ) -> None:
        """Adds a companion. Invariant: a user appears at most once per journey.

        Records CompanionAdded — the owner membership is part of JourneyCreated,
        not announced separately."""
        if any(companion.user_id == user_id for companion in self._companions):
            raise UserAlreadyCompanion(
                f"User '{user_id}' is already a companion of this journey"
            )
        self._companions.append(
            JourneyCompanion(user_id=user_id, role=role, permission=permission)
        )
        self.events.append(
            CompanionAdded(
                journey_id=self.id,
                companion_user_id=user_id,
                role=role,
                permission=permission,
                occurred_at=now,
            )
        )

    def remove_companion(self, user_id: UUID, now: datetime) -> None:
        """Removes a member. Invariants: the owner cannot be removed;
        removing an unknown user raises CompanionNotFound.

        Records CompanionRemoved — only when the removal actually happened."""
        companion = next(
            (
                companion
                for companion in self._companions
                if companion.user_id == user_id
            ),
            None,
        )
        if companion is None:
            raise CompanionNotFound(f"No member with user_id '{user_id}'")
        if companion.role == Role.OWNER:
            raise OwnerCannotBeRemoved("A journey always keeps its owner")
        self._companions.remove(companion)
        self.events.append(
            CompanionRemoved(
                journey_id=self.id,
                companion_user_id=user_id,
                occurred_at=now,
            )
        )

    def pull_events(self) -> list[DomainEvent]:
        """Returns all events that have been recorded since the last pull,
        and clears the internal list of recorded events."""
        events = self.events.copy()
        self.events.clear()
        return events

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Journey) and self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
