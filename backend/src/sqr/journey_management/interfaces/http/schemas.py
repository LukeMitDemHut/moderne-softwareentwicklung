"""Schemas: what the HTTP interface accepts and publishes."""

from datetime import date
from uuid import UUID

from pydantic import BaseModel

from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.journey_companion import JourneyCompanion


class CreateJourneyRequest(BaseModel):
    """The data a client sends to create a journey."""

    title: str
    start_date: date
    end_date: date


class CompanionReadModel(BaseModel):
    """The HTTP view of one journey member."""

    user_id: UUID
    role: str
    permission: str

    @classmethod
    def from_domain(cls, companion: JourneyCompanion) -> "CompanionReadModel":
        return cls(
            user_id=companion.user_id,
            role=companion.role,
            permission=companion.permission,
        )


class JourneyReadModel(BaseModel):
    """The HTTP view of a journey."""

    id: UUID
    title: str
    start_date: date
    end_date: date
    owner_user_id: UUID
    companions: list[CompanionReadModel]

    @classmethod
    def from_domain(cls, journey: Journey) -> "JourneyReadModel":
        return cls(
            id=journey.id,
            title=journey.title,
            start_date=journey.start_date,
            end_date=journey.end_date,
            owner_user_id=journey.owner.user_id,
            companions=[
                CompanionReadModel.from_domain(companion)
                for companion in journey.companions
            ],
        )
