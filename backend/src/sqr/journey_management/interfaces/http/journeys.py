"""HTTP adapter of the journey management context: routes for its use cases."""

from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from sqr.journey_management.application.commands.create_journey import (
    CreateJourney,
    CreateJourneyHandler,
)

from sqr.journey_management.application.queries.get_journey import (
    GetJourney,
    GetJourneyHandler,
)
from sqr.journey_management.interfaces.http.dependencies import (
    get_actor,
    get_create_journey_handler,
    get_journey_handler,
)
from sqr.journey_management.interfaces.http.schemas import (
    CreateJourneyRequest,
    JourneyReadModel,
)

router = APIRouter()


@router.get("/journey_management/get_journey/{journey_id}")
def get_journey(
    journey_id: UUID,
    actor: Annotated[UUID, Depends(get_actor)],
    handler: Annotated[GetJourneyHandler, Depends(get_journey_handler)],
) -> JourneyReadModel:
    """Answers the GetJourney use case with the journey's HTTP view."""
    journey = handler.execute(GetJourney(journey_id=journey_id, actor_id=actor))
    return JourneyReadModel.from_domain(journey)


@router.post("/journey_management/create_journey", status_code=201)
def create_journey(
        request: CreateJourneyRequest,
        actor: Annotated[UUID, Depends(get_actor)],
        handler: Annotated[CreateJourneyHandler, Depends(get_create_journey_handler)],
) -> JourneyReadModel:
    """Answers the CreateJourney use case with the created journey's HTTP view."""
    command = CreateJourney(
        user_id=actor,
        title=request.title,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    journey = handler.execute(command, now=datetime.now())
    return JourneyReadModel.from_domain(journey)