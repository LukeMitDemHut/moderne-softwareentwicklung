from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.domain.exceptions import (
    ActivityNotFound,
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
from sqr.journey_management.domain.journey.events.activity_details_changed import (
    ActivityDetailsChanged,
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
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=ActivityLocation(osm_id=654321, type=OsmType.NODE),
        start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
    )
    journey.add_activity(destination.id, activity, now=NOW)
    return journey, destination, activity


def test_change_activity_details_updates_fields_and_records_event():
    journey, destination, activity = _arrange()
    new_location = ActivityLocation(osm_id=777777, type=OsmType.WAY)
    new_start = datetime(2030, 1, 3, 10, 0, tzinfo=UTC)
    new_end = datetime(2030, 1, 3, 14, 0, tzinfo=UTC)

    journey.change_activity_details(
        activity_id=activity.id,
        destination_id=destination.id,
        name="Museumsbesuch",
        description="Moderne Kunst",
        location=new_location,
        start_datetime=new_start,
        end_datetime=new_end,
        now=NOW,
    )

    updated = journey.destinations[0].activities[0]
    assert updated.id == activity.id
    assert updated.name == "Museumsbesuch"
    assert updated.description == "Moderne Kunst"
    assert updated.location == new_location
    assert updated.start_datetime == new_start
    assert updated.end_datetime == new_end
    assert len(journey.events) == 4
    assert journey.events[3] == ActivityDetailsChanged(
        journey_id=journey.id,
        activity_id=activity.id,
        previous_destination_id=destination.id,
        destination_id=destination.id,
        name="Museumsbesuch",
        description="Moderne Kunst",
        location=new_location,
        start_datetime=new_start,
        end_datetime=new_end,
        occurred_at=NOW,
    )


def test_change_activity_details_moves_activity_to_another_destination():
    journey, first_destination, activity = _arrange()
    second_destination = Destination.create(
        name="Porto",
        location=DestinationLocation(osm_id=222222, type=OsmType.NODE),
        start_date=date(2030, 1, 5),
        end_date=date(2030, 1, 8),
    )
    journey.add_destination(second_destination, now=NOW)
    new_location = ActivityLocation(osm_id=777777, type=OsmType.WAY)
    new_start = datetime(2030, 1, 6, 9, 0, tzinfo=UTC)
    new_end = datetime(2030, 1, 6, 12, 0, tzinfo=UTC)

    journey.change_activity_details(
        activity_id=activity.id,
        destination_id=second_destination.id,
        name="Porto-Tour",
        description="Altstadt",
        location=new_location,
        start_datetime=new_start,
        end_datetime=new_end,
        now=NOW,
    )

    assert journey.destinations[0].activities == ()
    moved = journey.destinations[1].activities
    assert len(moved) == 1
    assert moved[0].id == activity.id
    assert moved[0].name == "Porto-Tour"
    assert moved[0].description == "Altstadt"
    assert moved[0].location == new_location
    assert moved[0].start_datetime == new_start
    assert moved[0].end_datetime == new_end
    assert journey.events[-1] == ActivityDetailsChanged(
        journey_id=journey.id,
        activity_id=activity.id,
        previous_destination_id=first_destination.id,
        destination_id=second_destination.id,
        name="Porto-Tour",
        description="Altstadt",
        location=new_location,
        start_datetime=new_start,
        end_datetime=new_end,
        occurred_at=NOW,
    )


def test_change_activity_details_with_identical_values_is_a_no_op():
    journey, destination, activity = _arrange()
    event_count = len(journey.events)

    journey.change_activity_details(
        activity_id=activity.id,
        destination_id=destination.id,
        name=activity.name,
        description=activity.description,
        location=activity.location,
        start_datetime=activity.start_datetime,
        end_datetime=activity.end_datetime,
        now=NOW,
    )

    assert len(journey.events) == event_count
    assert journey.destinations[0].activities == (activity,)
    assert activity.name == "Stadtführung"
    assert activity.description == "Historisches Zentrum"
    assert activity.location == ActivityLocation(osm_id=654321, type=OsmType.NODE)
    assert activity.start_datetime == datetime(2030, 1, 2, 9, 0, tzinfo=UTC)
    assert activity.end_datetime == datetime(2030, 1, 2, 12, 0, tzinfo=UTC)


def test_change_activity_details_rejects_timeframe_outside_destination():
    journey, destination, activity = _arrange()
    event_count = len(journey.events)
    original = (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    )

    with pytest.raises(InvalidActivityTimeframe):
        journey.change_activity_details(
            activity_id=activity.id,
            destination_id=destination.id,
            name="Museumsbesuch",
            description="Moderne Kunst",
            location=ActivityLocation(osm_id=777777, type=OsmType.WAY),
            start_datetime=datetime(2030, 1, 6, 9, 0, tzinfo=UTC),
            end_datetime=datetime(2030, 1, 6, 12, 0, tzinfo=UTC),
            now=NOW,
        )

    assert (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    ) == original
    assert journey.destinations[0].activities == (activity,)
    assert len(journey.events) == event_count


def test_move_activity_rejects_timeframe_outside_target_destination():
    journey, _first_destination, activity = _arrange()
    second_destination = Destination.create(
        name="Porto",
        location=DestinationLocation(osm_id=222222, type=OsmType.NODE),
        start_date=date(2030, 1, 5),
        end_date=date(2030, 1, 8),
    )
    journey.add_destination(second_destination, now=NOW)
    event_count = len(journey.events)
    original = (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    )

    with pytest.raises(InvalidActivityTimeframe):
        journey.change_activity_details(
            activity_id=activity.id,
            destination_id=second_destination.id,
            name="Porto-Tour",
            description="Altstadt",
            location=ActivityLocation(osm_id=777777, type=OsmType.WAY),
            start_datetime=datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
            end_datetime=datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
            now=NOW,
        )

    assert (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    ) == original
    assert journey.destinations[0].activities == (activity,)
    assert journey.destinations[1].activities == ()
    assert len(journey.events) == event_count


def test_change_activity_details_rejects_an_unknown_activity():
    journey, destination, activity = _arrange()
    event_count = len(journey.events)

    with pytest.raises(ActivityNotFound):
        journey.change_activity_details(
            activity_id=uuid4(),
            destination_id=destination.id,
            name="Museumsbesuch",
            description="Moderne Kunst",
            location=ActivityLocation(osm_id=777777, type=OsmType.WAY),
            start_datetime=datetime(2030, 1, 3, 10, 0, tzinfo=UTC),
            end_datetime=datetime(2030, 1, 3, 14, 0, tzinfo=UTC),
            now=NOW,
        )

    assert journey.destinations[0].activities == (activity,)
    assert len(journey.events) == event_count


def test_change_activity_details_rejects_an_unknown_destination():
    journey, _destination, activity = _arrange()
    event_count = len(journey.events)
    original = (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    )

    with pytest.raises(DestinationNotFound):
        journey.change_activity_details(
            activity_id=activity.id,
            destination_id=uuid4(),
            name="Museumsbesuch",
            description="Moderne Kunst",
            location=ActivityLocation(osm_id=777777, type=OsmType.WAY),
            start_datetime=datetime(2030, 1, 3, 10, 0, tzinfo=UTC),
            end_datetime=datetime(2030, 1, 3, 14, 0, tzinfo=UTC),
            now=NOW,
        )

    assert (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    ) == original
    assert journey.destinations[0].activities == (activity,)
    assert len(journey.events) == event_count
