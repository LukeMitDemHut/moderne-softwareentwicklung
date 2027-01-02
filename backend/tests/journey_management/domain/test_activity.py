from dataclasses import replace
from datetime import UTC, datetime
from uuid import UUID

import pytest

from sqr.journey_management.domain.exceptions import (
    InvalidActivityDescription,
    InvalidActivityLocation,
    InvalidActivityName,
    InvalidActivityTimeframe,
)
from sqr.journey_management.domain.journey.activity import Activity
from sqr.journey_management.domain.journey.activity_location import ActivityLocation
from sqr.journey_management.domain.journey.destination_location import OsmType

START = datetime(2030, 1, 1, 9, 0, tzinfo=UTC)
END = datetime(2030, 1, 1, 12, 0, tzinfo=UTC)


def _location():
    return ActivityLocation(osm_id=123456, type=OsmType.NODE)


def test_create_activity_with_valid_data_succeeds():
    location = _location()

    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=location,
        start_datetime=START,
        end_datetime=END,
    )

    assert isinstance(activity.id, UUID)
    assert activity.name == "Stadtführung"
    assert activity.description == "Historisches Zentrum"
    assert activity.location == location
    assert activity.start_datetime == START
    assert activity.end_datetime == END


@pytest.mark.parametrize("osm_id", [0, -1])
def test_activity_location_with_non_positive_osm_id_is_rejected(osm_id):
    with pytest.raises(InvalidActivityLocation):
        ActivityLocation(osm_id=osm_id, type=OsmType.NODE)


@pytest.mark.parametrize("name", ["", "   "])
def test_create_activity_with_blank_name_is_rejected(name):
    with pytest.raises(InvalidActivityName):
        Activity.create(
            name=name,
            description="Historisches Zentrum",
            location=_location(),
            start_datetime=START,
            end_datetime=END,
        )


def test_create_activity_strips_whitespace_around_name():
    activity = Activity.create(
        name="  Stadtführung  ",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity.name == "Stadtführung"


def test_create_activity_with_single_character_name_is_accepted():
    activity = Activity.create(
        name="A",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity.name == "A"


def test_create_activity_with_empty_description_is_accepted():
    activity = Activity.create(
        name="Stadtführung",
        description="",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity.description == ""


def test_create_activity_with_1000_character_description_is_accepted():
    description = "x" * 1000

    activity = Activity.create(
        name="Stadtführung",
        description=description,
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity.description == description


def test_create_activity_with_more_than_1000_character_description_is_rejected():
    with pytest.raises(InvalidActivityDescription):
        Activity.create(
            name="Stadtführung",
            description="x" * 1001,
            location=_location(),
            start_datetime=START,
            end_datetime=END,
        )


def test_create_activity_does_not_trim_description():
    activity = Activity.create(
        name="Stadtführung",
        description="  Historisches Zentrum\n",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity.description == "  Historisches Zentrum\n"


def test_create_activity_with_start_after_end_is_rejected():
    with pytest.raises(InvalidActivityTimeframe):
        Activity.create(
            name="Stadtführung",
            description="Historisches Zentrum",
            location=_location(),
            start_datetime=END,
            end_datetime=START,
        )


def test_create_activity_with_equal_start_and_end_is_accepted():
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=START,
    )

    assert activity.start_datetime == START
    assert activity.end_datetime == START


def test_activities_with_same_id_are_equal_even_if_name_differs():
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )
    renamed = replace(activity, name="Museumsbesuch")

    assert renamed == activity


def test_activities_with_identical_data_but_different_ids_are_not_equal():
    first = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )
    second = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert first != second


def test_activities_with_same_id_count_once_in_a_set():
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )
    renamed = replace(activity, name="Museumsbesuch")

    assert len({activity, renamed}) == 1


def test_activity_is_not_equal_to_other_types():
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )

    assert activity != activity.id


@pytest.mark.parametrize(
    ("changes", "error"),
    [
        ({"name": "   "}, InvalidActivityName),
        ({"description": "x" * 1001}, InvalidActivityDescription),
        (
            {"start_datetime": END, "end_datetime": START},
            InvalidActivityTimeframe,
        ),
    ],
    ids=["blank name", "description too long", "start after end"],
)
def test_change_activity_details_validates_local_rules_without_partial_change(
    changes, error
):
    activity = Activity.create(
        name="Stadtführung",
        description="Historisches Zentrum",
        location=_location(),
        start_datetime=START,
        end_datetime=END,
    )
    original = (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    )
    arguments = {
        "name": activity.name,
        "description": activity.description,
        "location": activity.location,
        "start_datetime": activity.start_datetime,
        "end_datetime": activity.end_datetime,
        **changes,
    }

    with pytest.raises(error):
        activity.change_details(**arguments)

    assert (
        activity.name,
        activity.description,
        activity.location,
        activity.start_datetime,
        activity.end_datetime,
    ) == original
