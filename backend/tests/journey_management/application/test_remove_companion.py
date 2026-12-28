from datetime import date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.application.commands.remove_companion import (
    RemoveCompanion,
    RemoveCompanionHandler,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.exceptions import (
    JourneyNotFound,
    OwnerCannotBeRemoved,
)
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_ID = UUID("22222222-2222-2222-2222-222222222222")


def _arrange(with_extra_companion: bool = False):
    """Returns (repo, journey) with a stored journey owned by OWNER_ID."""
    repo = InMemoryJourneyRepository()
    journey = Journey.create("Lissabon", date(2030, 1, 1), date(2030, 1, 5), NOW, OWNER_ID)
    if with_extra_companion:
        journey.share_journey(COMPANION_ID, now=NOW, role=Role.COMPANION, permission=Permission.READ)
    repo.save(journey)
    return repo, journey


def test_the_owner_removes_another_companion():
    repo, journey = _arrange(with_extra_companion=True)
    handler = RemoveCompanionHandler(repo)

    updated = handler.execute(
        RemoveCompanion(
            actor_id=OWNER_ID, journey_id=journey.id, companion_user_id=COMPANION_ID
        ),
        now=NOW,
    )

    assert {companion.user_id for companion in updated.companions} == {OWNER_ID}
    stored = repo.find_by_id(journey.id)
    assert {companion.user_id for companion in stored.companions} == {OWNER_ID}


def test_a_companion_can_remove_themselves():
    repo, journey = _arrange(with_extra_companion=True)
    handler = RemoveCompanionHandler(repo)

    updated = handler.execute(
        RemoveCompanion(
            actor_id=COMPANION_ID, journey_id=journey.id, companion_user_id=COMPANION_ID
        ),
        now=NOW,
    )

    assert {companion.user_id for companion in updated.companions} == {OWNER_ID}


def test_nobody_else_may_remove_a_companion():
    repo, journey = _arrange(with_extra_companion=True)
    handler = RemoveCompanionHandler(repo)

    with pytest.raises(NotPermitted):
        handler.execute(
            RemoveCompanion(
                actor_id=uuid4(),  # neither the owner nor the target
                journey_id=journey.id,
                companion_user_id=COMPANION_ID,
            ),
            now=NOW,
        )

    assert {companion.user_id for companion in journey.companions} == {
        OWNER_ID,
        COMPANION_ID,
    }


def test_an_unknown_journey_is_propagated_from_the_port():
    repo, _ = _arrange()
    handler = RemoveCompanionHandler(repo)

    with pytest.raises(JourneyNotFound):
        handler.execute(
            RemoveCompanion(
                actor_id=OWNER_ID, journey_id=uuid4(), companion_user_id=COMPANION_ID
            ),
            now=NOW,
        )


def test_the_owner_cannot_leave_their_own_journey():
    repo, journey = _arrange()
    handler = RemoveCompanionHandler(repo)

    # authority passes: the owner is allowed to remove a member —
    # the aggregate refuses anyway, because a journey keeps its owner.
    with pytest.raises(OwnerCannotBeRemoved):
        handler.execute(
            RemoveCompanion(
                actor_id=OWNER_ID, journey_id=journey.id, companion_user_id=OWNER_ID
            ),
            now=NOW,
        )


def test_the_removed_companion_is_persisted_through_the_repository():
    repo = InMemoryJourneyRepository()
    journey = Journey.create("Lissabon", date(2030, 1, 1), date(2030, 1, 5), NOW, OWNER_ID)
    journey.share_journey(COMPANION_ID, now=NOW, role=Role.COMPANION, permission=Permission.READ)
    repo.save(journey)
    handler = RemoveCompanionHandler(repo)

    handler.execute(
        RemoveCompanion(
            actor_id=OWNER_ID, journey_id=journey.id, companion_user_id=COMPANION_ID
        ),
        now=NOW,
    )

    stored = repo.find_by_id(journey.id)
    assert {companion.user_id for companion in stored.companions} == {OWNER_ID}
