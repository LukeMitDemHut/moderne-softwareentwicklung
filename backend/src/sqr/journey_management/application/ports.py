"""Application-layer ports: what the use cases need from the outside."""

from typing import Protocol

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


class EventPublisher(Protocol):
    """Publishes domain events for the application layer."""

    def publish(self, event: DomainEvent) -> None:
        """Hand one domain event to its subscribers."""
