from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.domain.exceptions import ActivityNotFound
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.events.activity_removed import (
    ActivityRemoved,
)
from sqr.journey_management.domain.journey.journey import Journey

NOW = datetime(2026, 11, 18, 10, 0, tzinfo=UTC)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")


def _arrange():
    journey = Journey.create(
        title="Portugal",
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
        now=NOW,
        user_id=USER_ID,
    )
    destination = Destination.create(
        name="Lissabon",
        location=DestinationLocation(osm_id=123456, type=OsmType.NODE),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )
    journey.add_destination(destination, now=NOW)
    first = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=ActivityLocation(osm_id=654321, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
    )
    second = Activity.create(
        name="Museumsbesuch",
        description="Moderne Kunst",
        location=ActivityLocation(osm_id=654322, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 3, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 3, 12, 0, tzinfo=UTC),
    )
    journey.add_activity(destination.id, first, now=NOW)
    journey.add_activity(destination.id, second, now=NOW)
    return journey, destination, first, second


def test_remove_activity_removes_only_that_activity_and_records_event():
    journey, destination, first, second = _arrange()

    journey.remove_activity(first.id, now=NOW)

    assert journey.destinations[0].activities == (second,)
    assert len(journey.events) == 5
    assert journey.events[-1] == ActivityRemoved(
        journey_id=journey.id,
        activity_id=first.id,
        destination_id=destination.id,
        name=first.name,
        occurred_at=NOW,
    )


def test_remove_activity_rejects_an_unknown_activity():
    journey, _destination, first, second = _arrange()
    event_count = len(journey.events)

    with pytest.raises(ActivityNotFound):
        journey.remove_activity(uuid4(), now=NOW)

    assert journey.destinations[0].activities == (first, second)
    assert len(journey.events) == event_count
