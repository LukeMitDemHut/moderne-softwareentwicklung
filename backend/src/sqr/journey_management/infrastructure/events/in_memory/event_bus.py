"""In-memory event bus for synchronous in-process delivery."""

import logging
from typing import Protocol

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent

logger = logging.getLogger(__name__)


class EventListener(Protocol):
    """A subscriber that receives published domain events."""

    def handle(self, event: DomainEvent) -> None:
        """React to a published event."""


class InMemoryEventBus:
    """Routes events only to listeners subscribed to their event type."""

    def __init__(self) -> None:
        self._listeners: dict[type[DomainEvent], list[EventListener]] = {}

    def subscribe(
        self, event_type: type[DomainEvent], listener: EventListener
    ) -> None:
        """Registers a listener for one event type."""
        self._listeners.setdefault(event_type, []).append(listener)

    def publish(self, event: DomainEvent) -> None:
        """Delivers an event to the listeners subscribed to its type.

        A failing listener is logged; it must not fail the publishing use case.
        """
        for listener in self._listeners.get(type(event), []):
            try:
                listener.handle(event)
            except Exception:
                logger.exception(
                    "Listener %r failed while handling event %r", listener, event
                )
