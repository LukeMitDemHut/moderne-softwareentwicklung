from datetime import UTC, date, datetime
from uuid import UUID

import pytest

from sqr.journey_management.domain.exceptions import (
    DestinationNameAlreadyExists,
    InvalidDestinationTimeframe,
)
from sqr.journey_management.domain.journey.destination import Destination
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.events.destination_added import (
    DestinationAdded,
)
from sqr.journey_management.domain.journey.journey import Journey

NOW = datetime(2026, 11, 18, 10, 0, tzinfo=UTC)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")


def _journey_with_destination_timeframe():
    return Journey.create(
        title="Portugal",
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 10),
        now=NOW,
        user_id=USER_ID,
    )


def _destination(
    name: str,
    start_date: date,
    end_date: date,
    osm_id: int = 123456,
) -> Destination:
    return Destination.create(
        name=name,
        location=DestinationLocation(osm_id=osm_id, type=OsmType.NODE),
        start_date=start_date,
        end_date=end_date,
    )


def test_add_destination_adds_it_to_the_journey():
    journey = _journey_with_destination_timeframe()
    destination = _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 4))

    journey.add_destination(destination, now=NOW)

    assert journey.destinations == (destination,)


def test_add_destination_rejects_duplicate_name_case_insensitively():
    journey = _journey_with_destination_timeframe()
    journey.add_destination(
        _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 4)), now=NOW
    )

    with pytest.raises(DestinationNameAlreadyExists):
        journey.add_destination(
            _destination("  LISSABON  ", date(2030, 1, 5), date(2030, 1, 6)),
            now=NOW,
        )

    assert len(journey.destinations) == 1


@pytest.mark.parametrize(
    ("start_date", "end_date"),
    [
        (date(2029, 12, 31), date(2030, 1, 2)),
        (date(2030, 1, 8), date(2030, 1, 11)),
    ],
)
def test_add_destination_rejects_a_timeframe_outside_the_journey(
    start_date, end_date
):
    journey = _journey_with_destination_timeframe()
    destination = _destination("Lissabon", start_date, end_date)

    with pytest.raises(InvalidDestinationTimeframe):
        journey.add_destination(destination, now=NOW)

    assert journey.destinations == ()


def test_add_destination_accepts_the_journey_boundaries():
    journey = _journey_with_destination_timeframe()
    destination = _destination("Lissabon", date(2030, 1, 1), date(2030, 1, 10))

    journey.add_destination(destination, now=NOW)

    assert journey.destinations == (destination,)


def test_add_destination_rejects_an_overlapping_timeframe():
    journey = _journey_with_destination_timeframe()
    journey.add_destination(
        _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 5)), now=NOW
    )

    with pytest.raises(InvalidDestinationTimeframe):
        journey.add_destination(
            _destination("Porto", date(2030, 1, 4), date(2030, 1, 6)), now=NOW
        )

    assert len(journey.destinations) == 1


def test_add_destination_rejects_a_day_stop_inside_a_multi_day_destination():
    journey = _journey_with_destination_timeframe()
    journey.add_destination(
        _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 5)), now=NOW
    )

    with pytest.raises(InvalidDestinationTimeframe):
        journey.add_destination(
            _destination("Sintra", date(2030, 1, 3), date(2030, 1, 3)), now=NOW
        )


def test_add_destination_allows_touching_timeframes_on_the_same_day():
    journey = _journey_with_destination_timeframe()
    first = _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 5))
    second = _destination("Porto", date(2030, 1, 5), date(2030, 1, 7))

    journey.add_destination(first, now=NOW)
    journey.add_destination(second, now=NOW)

    assert journey.destinations == (first, second)


def test_add_destination_allows_multiple_single_day_stops_on_the_same_day():
    journey = _journey_with_destination_timeframe()
    first = _destination("Belem", date(2030, 1, 5), date(2030, 1, 5), osm_id=1)
    second = _destination("Alfama", date(2030, 1, 5), date(2030, 1, 5), osm_id=2)

    journey.add_destination(first, now=NOW)
    journey.add_destination(second, now=NOW)

    assert journey.destinations == (first, second)


def test_add_destination_inserts_chronologically_by_timeframe():
    journey = _journey_with_destination_timeframe()
    later = _destination("Porto", date(2030, 1, 5), date(2030, 1, 7))
    earlier = _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 3))
    middle = _destination("Sintra", date(2030, 1, 4), date(2030, 1, 4))

    journey.add_destination(later, now=NOW)
    journey.add_destination(earlier, now=NOW)
    journey.add_destination(middle, now=NOW)

    assert journey.destinations == (earlier, middle, later)


def test_add_destination_records_destination_added_event():
    journey = _journey_with_destination_timeframe()
    destination = _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 4))

    journey.add_destination(destination, now=NOW)

    assert len(journey.events) == 2  # JourneyCreated + DestinationAdded
    added = journey.events[1]
    assert added == DestinationAdded(
        journey_id=journey.id,
        destination_id=destination.id,
        location=destination.location,
        name="Lissabon",
        start_date=destination.start_date,
        end_date=destination.end_date,
        occurred_at=NOW,
    )


def test_add_destination_checks_duplicate_name_before_timeframe_containment():
    journey = _journey_with_destination_timeframe()
    journey.add_destination(
        _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 4)), now=NOW
    )

    with pytest.raises(DestinationNameAlreadyExists):
        journey.add_destination(
            _destination("lissabon", date(2029, 12, 1), date(2029, 12, 2)),
            now=NOW,
        )


def test_add_destination_records_no_event_on_failure():
    journey = _journey_with_destination_timeframe()
    journey.add_destination(
        _destination("Lissabon", date(2030, 1, 2), date(2030, 1, 5)), now=NOW
    )
    event_count = len(journey.events)

    with pytest.raises(InvalidDestinationTimeframe):
        journey.add_destination(
            _destination("Porto", date(2030, 1, 4), date(2030, 1, 6)), now=NOW
        )

    assert len(journey.events) == event_count
