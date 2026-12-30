"""In-memory event bus for synchronous in-process delivery."""

from typing import Protocol

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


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
        """Delivers an event to the listeners subscribed to its type."""
        for listener in self._listeners.get(type(event), []):
            listener.handle(event)
