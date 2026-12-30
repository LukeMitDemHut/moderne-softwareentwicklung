from datetime import date, timedelta
from uuid import UUID

from fastapi.testclient import TestClient

from sqr.composition_root.app import create_app
from sqr.journey_management.domain.journey.events.domain_event import DomainEvent
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated

USER_ID = UUID("11111111-1111-1111-1111-111111111111")


class RecordingListener:
    def __init__(self) -> None:
        self.received: list[DomainEvent] = []

    def handle(self, event: DomainEvent) -> None:
        self.received.append(event)


def test_create_journey_route_publishes_journey_created_through_the_app_bus():
    app = create_app()
    listener = RecordingListener()
    app.state.event_bus.subscribe(JourneyCreated, listener)
    client = TestClient(app)
    headers = {"x-actor-id": str(USER_ID)}
    start_date = date.today() + timedelta(days=30)
    end_date = start_date + timedelta(days=5)

    response = client.post(
        "/api/journey_management/create_journey",
        json={
            "title": "Lissabon",
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        },
        headers=headers,
    )

    assert response.status_code == 201
    created = response.json()
    assert len(listener.received) == 1
    event = listener.received[0]
    assert isinstance(event, JourneyCreated)
    assert event.journey_id == UUID(created["id"])
    assert event.title == "Lissabon"
    assert event.start_date == start_date
    assert event.end_date == end_date
