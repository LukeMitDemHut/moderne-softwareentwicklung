from datetime import UTC, date, datetime

import pytest

from sqr.journey_management.domain.exceptions import InvalidActivityTimeframe
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)


def _destination() -> Destination:
    return Destination.create(
        name="Lissabon",
        location=DestinationLocation(osm_id=123456, type=OsmType.NODE),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
    )


def _activity(
    start_datetime: datetime = datetime(2030, 1, 2, 9, 0, tzinfo=UTC),
    end_datetime: datetime = datetime(2030, 1, 2, 12, 0, tzinfo=UTC),
) -> Activity:
    return Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=ActivityLocation(osm_id=654321, type=OsmType.NODE),
        start_datetime=start_datetime,
        end_datetime=end_datetime,
    )


def test_add_activity_adds_it_to_the_destination():
    destination = _destination()
    activity = _activity()

    destination.add_activity(activity)

    assert destination.activities == (activity,)


@pytest.mark.parametrize(
    ("start_datetime", "end_datetime"),
    [
        (
            datetime(2029, 12, 31, 23, 0, tzinfo=UTC),
            datetime(2030, 1, 1, 1, 0, tzinfo=UTC),
        ),
        (
            datetime(2030, 1, 10, 23, 0, tzinfo=UTC),
            datetime(2030, 1, 11, 0, 30, tzinfo=UTC),
        ),
    ],
)
def test_add_activity_rejects_a_timeframe_outside_the_destination(
    start_datetime, end_datetime
):
    destination = _destination()
    activity = _activity(start_datetime=start_datetime, end_datetime=end_datetime)

    with pytest.raises(InvalidActivityTimeframe):
        destination.add_activity(activity)

    assert destination.activities == ()


def test_add_activity_accepts_the_destination_boundaries():
    destination = _destination()
    activity = _activity(
        start_datetime=datetime(2030, 1, 1, 0, 0, tzinfo=UTC),
        end_datetime=datetime(2030, 1, 10, 23, 59, 59, tzinfo=UTC),
    )

    destination.add_activity(activity)

    assert destination.activities == (activity,)
