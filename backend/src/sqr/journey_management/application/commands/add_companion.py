"""Add Companion: the intent to invite a user into a journey. Owners only."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class AddCompanion:
    """The owner's intent to add a user to their journey."""

    actor_id: UUID
    journey_id: UUID
    companion_user_id: UUID
    role: Role = Role.COMPANION
    permission: Permission = Permission.READ


class AddCompanionHandler:
    """Authority: only the owner adds companions. Consistency: the aggregate."""

    def __init__(
        self, journey_repository: JourneyRepository, publisher: EventPublisher
    ):
        self._journeys = journey_repository
        self.publisher = publisher

    @publishes_events
    def execute(self, command: AddCompanion, now: datetime) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        if command.actor_id != journey.owner.user_id:
            raise NotPermitted("Only the journey owner may add companions")
        journey.share_journey(
            user_id=command.companion_user_id,
            now=now,
            role=command.role,
            permission=command.permission,
        )
        self._journeys.save(journey)
        return journey
