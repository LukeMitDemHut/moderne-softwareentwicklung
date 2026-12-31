import pytest

from sqr.journey_management.domain.journey.events.domain_event import DomainEvent


class FakePublisher:
    """Records published events for assertions in tests."""

    def __init__(self) -> None:
        self.published: list[DomainEvent] = []

    def publish(self, event: DomainEvent) -> None:
        self.published.append(event)


@pytest.fixture
def publisher() -> FakePublisher:
    return FakePublisher()
