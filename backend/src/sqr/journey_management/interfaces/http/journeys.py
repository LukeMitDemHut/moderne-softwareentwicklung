"""HTTP adapter of the journey management context: its use cases, route by route."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from sqr.journey_management.application.queries.get_journey import GetJourneyHandler
from sqr.journey_management.interfaces.http.dependencies import get_journey_handler
from sqr.journey_management.interfaces.http.schemas import JourneyReadModel

router = APIRouter()


@router.get("/journey_management/get_journey/{journey_id}")
def get_journey(
    journey_id: UUID,
    handler: Annotated[GetJourneyHandler, Depends(get_journey_handler)],
) -> JourneyReadModel:
    """Answers the GetJourney use case with the journey's published view."""
    journey = handler.execute(journey_id)
    return JourneyReadModel.from_domain(journey)
