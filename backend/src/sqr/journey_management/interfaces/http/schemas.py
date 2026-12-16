"""Read models: the published HTTP vocabulary of the journey management context.

A one-way view of the aggregates: built from them, never handed back to them.
"""

from datetime import date
from uuid import UUID

from pydantic import BaseModel

from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.journey_companion import JourneyCompanion


class CompanionReadModel(BaseModel):
    """One journey member: local vocabulary, the user only by identity."""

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
    """The GetJourney use case's published view of the journey aggregate."""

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
