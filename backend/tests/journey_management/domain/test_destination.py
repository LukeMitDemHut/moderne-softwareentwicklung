from dataclasses import replace
from datetime import date
from uuid import UUID

import pytest

from sqr.journey_management.domain.exceptions import (
    InvalidDestinationLocation,
    InvalidDestinationName,
    InvalidDestinationTimeframe,
)
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)


def _location():
    return DestinationLocation(osm_id=123456, type=OsmType.NODE)


def test_create_destination_with_valid_data_succeeds():
    location = _location()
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


@pytest.mark.parametrize("osm_id", [0, -1])
def test_destination_location_with_non_positive_osm_id_is_rejected(osm_id):
    with pytest.raises(InvalidDestinationLocation):
        DestinationLocation(osm_id=osm_id, type=OsmType.NODE)


@pytest.mark.parametrize("name", ["", "   "])
def test_create_destination_with_blank_name_is_rejected(name):
    with pytest.raises(InvalidDestinationName):
        Destination.create(
            name=name,
            location=_location(),
            start_date=date(2030, 1, 1),
            end_date=date(2030, 1, 5),
        )


def test_create_destination_strips_whitespace_around_name():
    destination = Destination.create(
        name="  Lissabon und Porto  ",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )

    assert destination.name == "Lissabon und Porto"


def test_create_destination_with_single_character_name_is_accepted():
    destination = Destination.create(
        name="A",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )

    assert destination.name == "A"


def test_create_destination_with_start_after_end_is_rejected():
    with pytest.raises(InvalidDestinationTimeframe):
        Destination.create(
            name="Lissabon",
            location=_location(),
            start_date=date(2030, 1, 5),
            end_date=date(2030, 1, 1),
        )


def test_create_destination_with_single_day_timeframe_is_accepted():
    day = date(2030, 1, 1)

    destination = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=day,
        end_date=day,
    )

    assert destination.start_date == day
    assert destination.end_date == day


def test_local_name_is_validated_before_timeframe_form():
    with pytest.raises(InvalidDestinationName):
        Destination.create(
            name="   ",
            location=_location(),
            start_date=date(2030, 1, 5),
            end_date=date(2030, 1, 1),
        )


def test_destinations_with_same_id_are_equal_even_if_name_differs():
    destination = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )
    renamed = replace(destination, name="Porto")

    assert renamed == destination


def test_destinations_with_identical_data_but_different_ids_are_not_equal():
    first = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )
    second = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )

    assert first != second


def test_destinations_with_same_id_count_once_in_a_set():
    destination = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )
    renamed = replace(destination, name="Porto")

    assert len({destination, renamed}) == 1


def test_destination_is_not_equal_to_other_types():
    destination = Destination.create(
        name="Lissabon",
        location=_location(),
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
    )

    assert destination != destination.id
