from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.domain.exceptions import (
    DestinationNotFound,
    InvalidActivityTimeframe,
)
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.events.activity_added import ActivityAdded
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
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=ActivityLocation(osm_id=654321, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
    )
    return journey, destination, activity


def test_add_activity_adds_it_to_the_destination():
    journey, destination, activity = _arrange()

    journey.add_activity(destination.id, activity, now=NOW)

    assert journey.destinations == (destination,)
    assert journey.destinations[0].activities == (activity,)


def test_add_activity_rejects_an_unknown_destination():
    journey, destination, activity = _arrange()
    event_count = len(journey.events)

    with pytest.raises(DestinationNotFound):
        journey.add_activity(uuid4(), activity, now=NOW)

    assert journey.destinations == (destination,)
    assert destination.activities == ()
    assert len(journey.events) == event_count


def test_add_activity_records_activity_added_event():
    journey, destination, activity = _arrange()

    journey.add_activity(destination.id, activity, now=NOW)

    assert len(journey.events) == 3  # JourneyCreated + DestinationAdded + ActivityAdded
    assert journey.events[2] == ActivityAdded(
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


def test_add_activity_records_no_event_when_destination_rejects_it():
    journey, destination, _ = _arrange()
    activity = Activity.create(
        name="Sintra",
        description="Tagesausflug",
        location=ActivityLocation(osm_id=654322, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 6, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 6, 12, 0, tzinfo=UTC),
    )
    event_count = len(journey.events)

    with pytest.raises(InvalidActivityTimeframe):
        journey.add_activity(destination.id, activity, now=NOW)

    assert destination.activities == ()
    assert len(journey.events) == event_count
