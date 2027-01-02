from datetime import UTC, date, datetime
from uuid import UUID

import pytest

from sqr.journey_management.application.commands.add_activity import (
    AddActivity,
    AddActivityHandler,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.events.activity_added import ActivityAdded
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_ID = UUID("22222222-2222-2222-2222-222222222222")
NON_MEMBER_ID = UUID("33333333-3333-3333-3333-333333333333")


def _location():
    return ActivityLocation(osm_id=654321, type=OsmType.NODE)


def _command(
    journey_id: UUID,
    destination_id: UUID,
    actor_id: UUID = OWNER_ID,
) -> AddActivity:
    return AddActivity(
        actor_id=actor_id,
        journey_id=journey_id,
        destination_id=destination_id,
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
    )


def _arrange(companion_permission: Permission | None = None):
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        title="Portugal",
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
        now=NOW,
        user_id=OWNER_ID,
    )
    destination = Destination.create(
        name="Lissabon",
        location=DestinationLocation(osm_id=123456, type=OsmType.NODE),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )
    journey.add_destination(destination, now=NOW)
    if companion_permission is not None:
        journey.share_journey(
            COMPANION_ID,
            now=NOW,
            role=Role.COMPANION,
            permission=companion_permission,
        )
    repo.save(journey)
    return repo, journey, destination


def test_a_member_with_write_permission_adds_an_activity(publisher):
    repo, journey, destination = _arrange()
    handler = AddActivityHandler(repo, publisher)

    updated = handler.execute(
        _command(journey.id, destination.id),
        now=NOW,
    )

    updated_destination = updated.destinations[0]
    assert len(updated_destination.activities) == 1
    activity = updated_destination.activities[0]
    assert activity.name == "Stadtführung"
    assert activity.description == "Historisches Zentrum"
    assert activity.location == _location()
    stored = repo.find_by_id(journey.id)
    assert stored.destinations == updated.destinations
    assert stored.destinations[0].activities == updated_destination.activities
    assert publisher.published == [
        ActivityAdded(
            journey_id=journey.id,
            destination_id=destination.id,
            activity_id=activity.id,
            name=activity.name,
            description=activity.description,
            location=activity.location,
            start_datetime=activity.start_datetime,
            end_datetime=activity.end_datetime,
            occurred_at=NOW,
        )
    ]
    assert updated.events == []


def test_a_companion_with_write_permission_can_add_an_activity(publisher):
    repo, journey, destination = _arrange(companion_permission=Permission.WRITE)
    handler = AddActivityHandler(repo, publisher)

    updated = handler.execute(
        _command(journey.id, destination.id, actor_id=COMPANION_ID),
        now=NOW,
    )

    assert len(updated.destinations[0].activities) == 1
    assert repo.find_by_id(journey.id).destinations[0].activities == (
        updated.destinations[0].activities
    )
    assert len(publisher.published) == 1


def test_a_companion_with_read_permission_cannot_add_an_activity(publisher):
    repo, journey, destination = _arrange(companion_permission=Permission.READ)
    handler = AddActivityHandler(repo, publisher)

    with pytest.raises(NotPermitted):
        handler.execute(
            _command(journey.id, destination.id, actor_id=COMPANION_ID),
            now=NOW,
        )

    assert destination.activities == ()
    assert repo.find_by_id(journey.id).destinations[0].activities == ()
    assert publisher.published == []


def test_a_non_member_cannot_add_an_activity(publisher):
    repo, journey, destination = _arrange()
    handler = AddActivityHandler(repo, publisher)

    with pytest.raises(NotPermitted):
        handler.execute(
            _command(journey.id, destination.id, actor_id=NON_MEMBER_ID),
            now=NOW,
        )

    assert destination.activities == ()
    assert repo.find_by_id(journey.id).destinations[0].activities == ()
    assert publisher.published == []
