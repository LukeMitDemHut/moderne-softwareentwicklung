from uuid import UUID

from sqr.journey_management.domain.journey.journey_companion import JourneyCompanion
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role

USER_ID = UUID("11111111-1111-1111-1111-111111111111")
OTHER_USER_ID = UUID("22222222-2222-2222-2222-222222222222")


def test_companion_carries_user_role_and_permission():
    companion = JourneyCompanion(
        user_id=USER_ID, role=Role.OWNER, permission=Permission.WRITE
    )

    assert companion.user_id == USER_ID
    assert companion.role == "OWNER"
    assert companion.permission == "write"


def test_companions_with_the_same_user_id_are_equal():
    first = JourneyCompanion(
        user_id=USER_ID, role=Role.OWNER, permission=Permission.WRITE
    )
    second = JourneyCompanion(
        user_id=USER_ID, role=Role.COMPANION, permission=Permission.READ
    )

    assert first == second


def test_companions_with_different_user_ids_are_not_equal():
    first = JourneyCompanion(
        user_id=USER_ID, role=Role.OWNER, permission=Permission.WRITE
    )
    second = JourneyCompanion(
        user_id=OTHER_USER_ID, role=Role.OWNER, permission=Permission.WRITE
    )

    assert first != second


def test_companions_with_the_same_user_id_count_once_in_a_set():
    first = JourneyCompanion(
        user_id=USER_ID, role=Role.OWNER, permission=Permission.WRITE
    )
    second = JourneyCompanion(
        user_id=USER_ID, role=Role.COMPANION, permission=Permission.READ
    )

    assert len({first, second}) == 1
