from datetime import date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.application.commands.add_companion import (
    AddCompanion,
    AddCompanionHandler,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.exceptions import UserAlreadyCompanion
from sqr.journey_management.domain.journey.events.companion_added import CompanionAdded
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)
from fake_publisher import FakePublisher

NOW = datetime(2026, 12, 1, 10, 0)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_ID = UUID("22222222-2222-2222-2222-222222222222")


def _arrange():
    """Returns (repo, journey) with a stored journey owned by OWNER_ID."""
    repo = InMemoryJourneyRepository()
    journey = Journey.create("Lissabon", date(2030, 1, 1), date(2030, 1, 5), NOW, OWNER_ID)
    repo.save(journey)
    return repo, journey


def test_the_owner_adds_a_companion():
    repo, journey = _arrange()
    publisher = FakePublisher()
    handler = AddCompanionHandler(repo, publisher)

    updated = handler.execute(
        AddCompanion(
            actor_id=OWNER_ID,
            journey_id=journey.id,
            companion_user_id=COMPANION_ID,
            role=Role.COMPANION,
            permission=Permission.READ,
        ),
        now=NOW,
    )

    assert {companion.user_id for companion in updated.companions} == {
        OWNER_ID,
        COMPANION_ID,
    }
    stored = repo.find_by_id(journey.id)
    assert stored.owner.user_id == OWNER_ID
    assert {companion.user_id for companion in stored.companions} == {
        OWNER_ID,
        COMPANION_ID,
    }
    assert publisher.published == [
        CompanionAdded(
            journey_id=journey.id,
            companion_user_id=COMPANION_ID,
            role=Role.COMPANION,
            permission=Permission.READ,
            occurred_at=NOW,
        )
    ]
    assert updated.events == []


def test_only_the_owner_can_add_companions():
    repo, journey = _arrange()
    publisher = FakePublisher()
    handler = AddCompanionHandler(repo, publisher)

    with pytest.raises(NotPermitted):
        handler.execute(
            AddCompanion(
                actor_id=uuid4(),  # neither owner nor the target
                journey_id=journey.id,
                companion_user_id=COMPANION_ID,
                role="COMPANION",
                permission="read",
            ),
            now=NOW,
        )

    assert {companion.user_id for companion in journey.companions} == {OWNER_ID}
    assert publisher.published == []


def test_adding_an_already_added_member_is_propagated_from_the_domain():
    repo, journey = _arrange()
    publisher = FakePublisher()
    handler = AddCompanionHandler(repo, publisher)
    handler.execute(
        AddCompanion(actor_id=OWNER_ID, journey_id=journey.id, companion_user_id=COMPANION_ID),
        now=NOW,
    )

    with pytest.raises(UserAlreadyCompanion):
        handler.execute(
            AddCompanion(
                actor_id=OWNER_ID, journey_id=journey.id, companion_user_id=COMPANION_ID
            ),
            now=NOW,
        )

    assert len(publisher.published) == 1


def test_the_added_companion_is_persisted_through_the_repository():
    repo = InMemoryJourneyRepository()
    journey = Journey.create("Lissabon", date(2030, 1, 1), date(2030, 1, 5), NOW, OWNER_ID)
    repo.save(journey)
    handler = AddCompanionHandler(repo, FakePublisher())

    handler.execute(
        AddCompanion(
            actor_id=OWNER_ID,
            journey_id=journey.id,
            companion_user_id=COMPANION_ID,
            role=Role.COMPANION,
            permission=Permission.READ,
        ),
        now=NOW,
    )

    stored = repo.find_by_id(journey.id)
    assert {companion.user_id for companion in stored.companions} == {
        OWNER_ID,
        COMPANION_ID,
    }