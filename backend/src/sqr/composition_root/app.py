"""The composition root: the one place that may import every context."""

from fastapi import FastAPI

from sqr.composition_root.identification import current_actor_from_header
from sqr.journey_management.infrastructure.events.in_memory.event_bus import (
    InMemoryEventBus,
)
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)
from sqr.journey_management.interfaces.http.errors import register_exception_handlers
from sqr.journey_management.interfaces.http.journeys import router as journeys_router


def create_app() -> FastAPI:
    """Assembles the application object that every adapter shares."""
    app = FastAPI()
    app.state.current_actor = current_actor_from_header
    app.state.journey_repository = InMemoryJourneyRepository()
    app.state.event_bus = InMemoryEventBus()

    @app.get("/api/health")
    def health() -> dict[str, str]:
        """Answers that the process is alive."""
        return {"status": "ok"}

    app.include_router(journeys_router, prefix="/api")
    register_exception_handlers(app)
    return app
