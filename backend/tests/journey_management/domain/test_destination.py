from datetime import date
from uuid import UUID

from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)


def test_create_destination_with_valid_data_succeeds():
    location = DestinationLocation(osm_id=123456, type=OsmType.NODE)
    start = date(2030, 1, 1)
    end = date(2030, 1, 5)

    destination = Destination.create(
        name="Lissabon",
        location=location,
        start_date=start,
        end_date=end,
    )

    assert isinstance(destination.id, UUID)
    assert destination.name == "Lissabon"
    assert destination.location == location
    assert destination.start_date == start
    assert destination.end_date == end
