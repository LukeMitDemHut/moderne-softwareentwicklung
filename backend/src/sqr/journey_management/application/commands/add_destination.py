"""Add Destination: the intent to add a stop to a journey."""

from dataclasses import dataclass
from datetime import date, datetime
from uuid import UUID

from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
)
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.repositories import JourneyRepository


@dataclass(frozen=True)
class AddDestination:
    """The intent to add a destination to a journey."""

    actor_id: UUID
    journey_id: UUID
    location: DestinationLocation
    name: str
    start_date: date
    end_date: date


class AddDestinationHandler:
    """Adds a destination through the Journey aggregate."""

    def __init__(self, journey_repository: JourneyRepository):
        self._journeys = journey_repository

    def execute(self, command: AddDestination, now: datetime) -> Journey:
        journey = self._journeys.find_by_id(command.journey_id)
        destination = Destination.create(
            name=command.name,
            location=command.location,
            start_date=command.start_date,
            end_date=command.end_date,
        )
        journey.add_destination(destination, now=now)
        self._journeys.save(journey)
        return journey
