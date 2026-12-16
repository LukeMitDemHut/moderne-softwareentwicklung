"""The composition root: the one place in the codebase that may import every context."""

from fastapi import FastAPI

from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)
from sqr.journey_management.interfaces.http.journeys import router as journeys_router


def create_app() -> FastAPI:
    """Assembles the single application object that every adapter shares."""
    app = FastAPI()
    app.state.journey_repository = InMemoryJourneyRepository()

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Answers, per probe, that this process is alive. Nothing more is promised."""
        return {"status": "ok"}

    app.include_router(journeys_router, prefix="/api")
    return app
