from datetime import UTC, datetime
from uuid import UUID

from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination_location import OsmType


def test_create_activity_with_valid_data_succeeds():
    location = ActivityLocation(osm_id=123456, type=OsmType.NODE)
    start = datetime(2030, 1, 1, 9, 0, tzinfo=UTC)
    end = datetime(2030, 1, 1, 12, 0, tzinfo=UTC)

    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=location,
        start_datetime=start,
        end_datetime=end,
    )

    assert isinstance(activity.id, UUID)
    assert activity.name == "Stadtführung"
    assert activity.description == "Historisches Zentrum"
    assert activity.location == location
    assert activity.start_datetime == start
    assert activity.end_datetime == end
