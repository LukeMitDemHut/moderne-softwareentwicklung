from dataclasses import replace
from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.domain.exceptions import (
    CompanionNotFound,
    InvalidJourneyTimeframe,
    InvalidJourneyTitle,
    OwnerCannotBeRemoved,
    UserAlreadyCompanion,
)
from sqr.journey_management.domain.journey.events.journey_created import JourneyCreated
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role

NOW = datetime(
    2026, 11, 18, 10, 0, tzinfo=UTC
)  # fixed point in time, so the test result never depends on the real clock
USER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_USER_ID = UUID("22222222-2222-2222-2222-222222222222")


def test_create_journey_with_valid_timeframe_succeeds():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    assert journey.title == "Lissabon"


def test_create_journey_with_start_after_end_is_rejected():
    start = date(2026, 12, 8)
    end = date(2026, 12, 1)

    with pytest.raises(InvalidJourneyTimeframe):  # expects exactly this error
        Journey.create(
            title="Lissabon", start_date=start, end_date=end, now=NOW, user_id=USER_ID
        )


def test_create_journey_with_start_in_the_past_is_rejected():
    start = date(2026, 11, 1)  # before NOW (2026-11-18)
    end = date(2026, 12, 8)

    with pytest.raises(InvalidJourneyTimeframe):
        Journey.create(
            title="Lissabon", start_date=start, end_date=end, now=NOW, user_id=USER_ID
        )


def test_create_journey_with_start_today_is_rejected():
    start = NOW.date()  # exactly today: not "in the future"
    end = date(2026, 11, 25)

    with pytest.raises(InvalidJourneyTimeframe):
        Journey.create(
            title="Lissabon", start_date=start, end_date=end, now=NOW, user_id=USER_ID
        )


def test_create_journey_with_start_tomorrow_is_accepted():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 11, 19),  # NOW + 1 day
        end_date=date(2026, 11, 20),
        now=NOW,
        user_id=USER_ID,
    )
    assert journey.start_date == date(2026, 11, 19)


def test_create_journey_with_start_equal_to_end_is_rejected():
    same_day = date(2026, 12, 1)  # same day: not "start before end"

    with pytest.raises(InvalidJourneyTimeframe):
        Journey.create(
            title="Lissabon",
            start_date=same_day,
            end_date=same_day,
            now=NOW,
            user_id=USER_ID,
        )


def test_create_journey_with_end_one_day_after_start_is_accepted():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 2),  # smallest valid timeframe
        now=NOW,
        user_id=USER_ID,
    )
    assert journey.end_date == date(2026, 12, 2)


def test_create_journey_uses_the_given_now_value():
    start = date(2026, 12, 1)
    end = date(2026, 12, 8)
    early_now = datetime(2026, 11, 18, 10, 0, tzinfo=UTC)
    late_now = datetime(2026, 12, 5, 10, 0, tzinfo=UTC)

    # with now = 18 Nov the start lies in the future: accepted
    Journey.create(
        title="Lissabon", start_date=start, end_date=end, now=early_now, user_id=USER_ID
    )

    # with today = 5 Dec the same start lies in the past: rejected
    with pytest.raises(InvalidJourneyTimeframe):
        Journey.create(
            title="Lissabon",
            start_date=start,
            end_date=end,
            now=late_now,
            user_id=USER_ID,
        )


@pytest.mark.parametrize("title", ["", "   "])  # runs the test once per value
def test_create_journey_with_blank_title_is_rejected(title):
    start = date(2026, 12, 1)
    end = date(2026, 12, 8)

    with pytest.raises(InvalidJourneyTitle):
        Journey.create(
            title=title, start_date=start, end_date=end, now=NOW, user_id=USER_ID
        )


def test_create_journey_with_single_character_title_is_accepted():
    start = date(2026, 12, 1)
    end = date(2026, 12, 8)

    journey = Journey.create(
        title="A", start_date=start, end_date=end, now=NOW, user_id=USER_ID
    )  # lower bound: no minimum length

    assert journey.title == "A"


def test_create_journey_records_journey_created_event():
    start = date(2026, 12, 1)
    end = date(2026, 12, 8)

    journey = Journey.create(
        title="Lissabon", start_date=start, end_date=end, now=NOW, user_id=USER_ID
    )

    assert journey.events == [
        JourneyCreated(
            journey_id=journey.id,
            title="Lissabon",
            start_date=start,
            end_date=end,
            occurred_at=NOW,
        )
    ]


def test_create_journey_strips_whitespace_around_title():
    start = date(2026, 12, 1)
    end = date(2026, 12, 8)

    journey = Journey.create(
        title="  Lissabon und Porto  ",
        start_date=start,
        end_date=end,
        now=NOW,
        user_id=USER_ID,
    )

    assert journey.title == "Lissabon und Porto"
    assert journey.events[0].title == "Lissabon und Porto"


def test_journeys_with_same_id_are_equal_even_if_title_differs():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    renamed = replace(journey, title="Lissabon und Porto")

    assert renamed == journey


def test_journeys_with_identical_data_but_different_ids_are_not_equal():
    first = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    second = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    assert first != second


def test_journeys_with_same_id_count_once_in_a_set():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    renamed = replace(journey, title="Lissabon und Porto")

    assert len({journey, renamed}) == 1


def test_journey_is_not_equal_to_other_types():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    assert journey != journey.id


def test_create_journey_assigns_the_creator_as_owner_companion():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    assert journey.owner.user_id == USER_ID
    assert journey.owner.role == "OWNER"


def test_share_journey_adds_a_companion():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    journey.share_journey(
        user_id=COMPANION_USER_ID,
        role=Role.COMPANION,
        permission=Permission.READ,
        now=NOW,
    )

    assert {companion.user_id for companion in journey.companions} == {
        USER_ID,
        COMPANION_USER_ID,
    }


def test_sharing_with_an_already_added_user_is_rejected():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    journey.share_journey(
        user_id=COMPANION_USER_ID,
        role=Role.COMPANION,
        permission=Permission.READ,
        now=NOW,
    )

    with pytest.raises(UserAlreadyCompanion):
        journey.share_journey(
            user_id=COMPANION_USER_ID,
            role=Role.COMPANION,
            permission=Permission.READ,
            now=NOW,
        )


def test_removing_a_companion_removes_the_membership():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    journey.share_journey(
        user_id=COMPANION_USER_ID,
        role=Role.COMPANION,
        permission=Permission.READ,
        now=NOW,
    )

    journey.remove_companion(user_id=COMPANION_USER_ID, now=NOW)

    assert {companion.user_id for companion in journey.companions} == {USER_ID}


def test_removing_the_owner_is_refused():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    with pytest.raises(OwnerCannotBeRemoved):
        journey.remove_companion(user_id=USER_ID, now=NOW)

    assert journey.owner.user_id == USER_ID  # the journey keeps its owner


def test_removing_an_unknown_user_raises_companion_not_found():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    with pytest.raises(CompanionNotFound):
        journey.remove_companion(user_id=uuid4(), now=NOW)


def test_share_journey_appends_a_companion_added_event():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )

    journey.share_journey(
        user_id=COMPANION_USER_ID,
        role=Role.COMPANION,
        permission=Permission.READ,
        now=NOW,
    )

    assert (
        len(journey.events) == 2
    )  # JourneyCreated + CompanionAdded; the owner is not re-announced
    added = journey.events[1]
    assert added.journey_id == journey.id
    assert added.companion_user_id == COMPANION_USER_ID
    assert added.role == "COMPANION"
    assert added.permission == "read"
    assert added.occurred_at == NOW


def test_pull_events_returns_collected_events_and_clears_them():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    expected = [
        JourneyCreated(
            journey_id=journey.id,
            title="Lissabon",
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 8),
            occurred_at=NOW,
        )
    ]

    events = journey.pull_events()

    assert events == expected
    assert journey.events == []


def test_remove_companion_appends_a_companion_removed_event():
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 8),
        now=NOW,
        user_id=USER_ID,
    )
    journey.share_journey(
        user_id=COMPANION_USER_ID,
        role=Role.COMPANION,
        permission=Permission.READ,
        now=NOW,
    )

    journey.remove_companion(user_id=COMPANION_USER_ID, now=NOW)

    assert len(journey.events) == 3  # JourneyCreated, CompanionAdded, CompanionRemoved
    removed = journey.events[2]
    assert removed.journey_id == journey.id
    assert removed.companion_user_id == COMPANION_USER_ID
    assert removed.occurred_at == NOW
