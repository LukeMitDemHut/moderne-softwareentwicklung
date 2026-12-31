from dataclasses import dataclass, field
from datetime import date, datetime
from uuid import UUID, uuid4

from sqr.journey_management.domain.exceptions import (
    CompanionNotFound,
    InvalidJourneyTimeframe,
    InvalidJourneyTitle,
    OwnerCannotBeRemoved,
    UserAlreadyCompanion,
)
from sqr.journey_management.domain.journey.events.companion_added import CompanionAdded
from sqr.journey_management.domain.journey.events.companion_removed import (
    CompanionRemoved,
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
