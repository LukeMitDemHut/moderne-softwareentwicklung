"""Providers: what the HTTP adapter needs per request, from the composition root's state."""

from typing import Annotated

from fastapi import Depends, Request

from sqr.journey_management.application.queries.get_journey import GetJourneyHandler
from sqr.journey_management.domain.repositories import JourneyRepository


def get_journey_repository(request: Request) -> JourneyRepository:
    """The port as chosen by the composition root — the adapter never appears here."""
    return request.app.state.journey_repository


def get_journey_handler(
    journeys: Annotated[JourneyRepository, Depends(get_journey_repository)],
) -> GetJourneyHandler:
    """Built per request: the handler is stateless, so construction is free."""
    return GetJourneyHandler(journeys)
