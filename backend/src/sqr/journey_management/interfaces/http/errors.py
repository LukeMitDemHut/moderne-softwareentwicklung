"""Error contracts: the HTTP answers to domain and application errors."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.exceptions import (
    InvalidJourneyTimeframe,
    InvalidJourneyTitle,
    JourneyNotFound,
)


def not_found(request: Request, exc: JourneyNotFound) -> Response:
    """Answers a journey miss with HTTP 404."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


def forbidden(request: Request, exc: NotPermitted) -> Response:
    """Answers a refused use case with HTTP 403."""
    return JSONResponse(status_code=403, content={"detail": str(exc)})


def unprocessable(
        request: Request, exc: InvalidJourneyTimeframe | InvalidJourneyTitle
) -> Response:
    """Answers invalid journey data with HTTP 422."""
    return JSONResponse(status_code=422, content={"detail": str(exc)})


def register_exception_handlers(app: FastAPI) -> None:
    """Gives the context's error contracts to the application object."""
    # Starlette's registry types handlers for any Exception; FastAPI passes
    # exactly the registered type at runtime.
    app.add_exception_handler(JourneyNotFound, not_found)  # type: ignore[arg-type]
    app.add_exception_handler(NotPermitted, forbidden)  # type: ignore[arg-type]
    app.add_exception_handler(InvalidJourneyTimeframe, unprocessable)  # type: ignore[arg-type]
    app.add_exception_handler(InvalidJourneyTitle, unprocessable)  # type: ignore[arg-type]
