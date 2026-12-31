from datetime import UTC, date, datetime
from uuid import UUID

from sqr.journey_management.application.commands.add_destination import (
    AddDestination,
    AddDestinationHandler,
)
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")


def _arrange():
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        "Lissabon",
        date(2030, 1, 1),
        date(2030, 1, 10),
        NOW,
        OWNER_ID,
    )
    repo.save(journey)
    return repo, journey


def test_a_member_with_write_permission_adds_a_destination():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)
    location = DestinationLocation(osm_id=123456, type=OsmType.NODE)

    updated = handler.execute(
        AddDestination(
            actor_id=OWNER_ID,
            journey_id=journey.id,
            location=location,
            name="Lissabon",
            start_date=date(2030, 1, 2),
            end_date=date(2030, 1, 4),
        ),
        now=NOW,
    )

    assert len(updated.destinations) == 1
    destination = updated.destinations[0]
    assert destination.name == "Lissabon"
    assert destination.location == location
    stored = repo.find_by_id(journey.id)
    assert stored.destinations == updated.destinations
