"""Create Journey: the intent to plan a new trip, and the use case that fulfils it."""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqr.journey_management.application.aspects.publishes_events import (
    publishes_events,
)
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class CreateJourney:
    """The user's intent: who creates the journey, its title and timeframe."""

    user_id: UUID
    title: str
    start_date: date
    end_date: date


class CreateJourneyHandler:
    """Orchestrates the use case: hand the intent to the domain, then persist."""

    def __init__(
        self, journey_repository: JourneyRepository, publisher: EventPublisher
    ):
        self._journeys = journey_repository
        self.publisher = publisher

    @publishes_events
    def execute(self, command: CreateJourney, now: datetime) -> Journey:
        journey = Journey.create(
            user_id=command.user_id,
            title=command.title,
            start_date=command.start_date,
            end_date=command.end_date,
            now=now,
        )
        self._journeys.save(journey)
        return journey
