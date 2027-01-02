from datetime import UTC, date, datetime
from uuid import UUID

import pytest

from sqr.journey_management.application.commands.change_activity_details import (
    ChangeActivityDetails,
    ChangeActivityDetailsHandler,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.events.activity_details_changed import (
    ActivityDetailsChanged,
)
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_ID = UUID("22222222-2222-2222-2222-222222222222")


def _new_location():
    return ActivityLocation(osm_id=777777, type=OsmType.WAY)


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
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=ActivityLocation(osm_id=654321, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
    )
    journey.add_activity(destination.id, activity, now=NOW)
    if companion_permission is not None:
        journey.share_journey(
            COMPANION_ID,
            now=NOW,
            role=Role.COMPANION,
            permission=companion_permission,
        )
    repo.save(journey)
    return repo, journey, destination, activity


def _command(
    journey_id: UUID,
    destination_id: UUID,
    activity_id: UUID,
    actor_id: UUID = OWNER_ID,
):
    return ChangeActivityDetails(
        actor_id=actor_id,
        journey_id=journey_id,
        activity_id=activity_id,
        destination_id=destination_id,
        name="Museumsbesuch",
        description="Moderne Kunst",
        location=_new_location(),
        start_datetime=datetime(2030, 1, 3, 10, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 3, 14, 0, tzinfo=UTC),
    )


def test_a_member_with_write_permission_changes_activity_details(publisher):
    repo, journey, destination, activity = _arrange()
    handler = ChangeActivityDetailsHandler(repo, publisher)

    updated = handler.execute(
        _command(journey.id, destination.id, activity.id),
        now=NOW,
    )

    changed = updated.destinations[0].activities[0]
    assert changed.id == activity.id
    assert changed.name == "Museumsbesuch"
    assert changed.description == "Moderne Kunst"
    assert changed.location == _new_location()
    assert changed.start_datetime == datetime(2030, 1, 3, 10, 0, tzinfo=UTC)
    assert changed.end_datetime == datetime(2030, 1, 3, 14, 0, tzinfo=UTC)
    stored = repo.find_by_id(journey.id)
    assert stored.destinations[0].activities == updated.destinations[0].activities
    assert publisher.published == [
        ActivityDetailsChanged(
            journey_id=journey.id,
            activity_id=activity.id,
            previous_destination_id=destination.id,
            destination_id=destination.id,
            name="Museumsbesuch",
            description="Moderne Kunst",
            location=_new_location(),
            start_datetime=datetime(2030, 1, 3, 10, 0, tzinfo=UTC),
            end_datetime=datetime(2030, 1, 3, 14, 0, tzinfo=UTC),
            occurred_at=NOW,
        )
    ]
    assert updated.events == []


def test_a_companion_with_write_permission_can_change_activity_details(publisher):
    repo, journey, destination, activity = _arrange(
        companion_permission=Permission.WRITE
    )
    handler = ChangeActivityDetailsHandler(repo, publisher)

    updated = handler.execute(
        _command(
            journey.id,
            destination.id,
            activity.id,
            actor_id=COMPANION_ID,
        ),
        now=NOW,
    )

    assert updated.destinations[0].activities[0].name == "Museumsbesuch"
    stored = repo.find_by_id(journey.id)
    assert stored.destinations[0].activities[0].name == "Museumsbesuch"
    assert len(publisher.published) == 1


def test_a_companion_with_read_permission_cannot_change_activity_details(publisher):
    repo, journey, destination, activity = _arrange(
        companion_permission=Permission.READ
    )
    handler = ChangeActivityDetailsHandler(repo, publisher)

    with pytest.raises(NotPermitted):
        handler.execute(
            _command(
                journey.id,
                destination.id,
                activity.id,
                actor_id=COMPANION_ID,
            ),
            now=NOW,
        )

    stored = repo.find_by_id(journey.id)
    assert stored.destinations[0].activities[0].name == "Stadtführung"
    assert publisher.published == []
