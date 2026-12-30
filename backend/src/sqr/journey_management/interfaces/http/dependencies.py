"""Providers: what the HTTP adapter needs per request."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request

from sqr.journey_management.application.commands.create_journey import (
    CreateJourneyHandler,
)
from sqr.journey_management.application.ports import EventPublisher
from sqr.journey_management.application.queries.get_journey import GetJourneyHandler
from sqr.journey_management.domain.repositories import JourneyRepository


def get_actor(request: Request) -> UUID:
    """Resolves the acting user for this request."""
    return request.app.state.current_actor(request)


def get_journey_repository(request: Request) -> JourneyRepository:
    """Fetches the application's journey repository."""
    return request.app.state.journey_repository


def get_event_publisher(request: Request) -> EventPublisher:
    """Fetches the application's event publisher."""
    return request.app.state.event_bus


def get_journey_handler(
    journeys: Annotated[JourneyRepository, Depends(get_journey_repository)],
) -> GetJourneyHandler:
    """Builds the GetJourney handler for this request."""
    return GetJourneyHandler(journeys)


def get_create_journey_handler(
        journeys: Annotated[JourneyRepository, Depends(get_journey_repository)],
        publisher: Annotated[EventPublisher, Depends(get_event_publisher)],
) -> CreateJourneyHandler:
    """Builds the CreateJourney handler for this request."""
    return CreateJourneyHandler(journeys, publisher)
