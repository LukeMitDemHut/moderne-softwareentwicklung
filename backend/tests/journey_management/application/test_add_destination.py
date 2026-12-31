from datetime import UTC, date, datetime
from uuid import UUID, uuid4

import pytest

from sqr.journey_management.application.commands.add_destination import (
    AddDestination,
    AddDestinationHandler,
)
from sqr.journey_management.application.errors import NotPermitted
from sqr.journey_management.domain.exceptions import (
    DestinationNameAlreadyExists,
    InvalidDestinationName,
    JourneyNotFound,
)
from sqr.journey_management.domain.journey.destination_location import (
    DestinationLocation,
    OsmType,
)
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.domain.journey.permission import Permission
from sqr.journey_management.domain.journey.role import Role
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
OWNER_ID = UUID("11111111-1111-1111-1111-111111111111")
COMPANION_ID = UUID("22222222-2222-2222-2222-222222222222")
NON_MEMBER_ID = UUID("33333333-3333-3333-3333-333333333333")


def _location():
    return DestinationLocation(osm_id=123456, type=OsmType.NODE)


def _command(
    journey_id: UUID,
    *,
    actor_id: UUID = OWNER_ID,
    name: str = "Lissabon",
    start_date: date = date(2030, 1, 2),
    end_date: date = date(2030, 1, 4),
) -> AddDestination:
    return AddDestination(
        actor_id=actor_id,
        journey_id=journey_id,
        location=_location(),
        name=name,
        start_date=start_date,
        end_date=end_date,
    )


def _arrange(companion_permission: Permission | None = None):
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        "Lissabon",
        date(2030, 1, 1),
        date(2030, 1, 10),
        NOW,
        OWNER_ID,
    )
    if companion_permission is not None:
        journey.share_journey(
            COMPANION_ID,
            now=NOW,
            role=Role.COMPANION,
            permission=companion_permission,
        )
    repo.save(journey)
    return repo, journey


def test_a_member_with_write_permission_adds_a_destination():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)

    updated = handler.execute(_command(journey.id), now=NOW)

    assert len(updated.destinations) == 1
    destination = updated.destinations[0]
    assert destination.name == "Lissabon"
    assert destination.location == _location()
    stored = repo.find_by_id(journey.id)
    assert stored.destinations == updated.destinations


def test_a_companion_with_write_permission_can_add_a_destination():
    repo, journey = _arrange(companion_permission=Permission.WRITE)
    handler = AddDestinationHandler(repo)

    updated = handler.execute(
        _command(journey.id, actor_id=COMPANION_ID), now=NOW
    )

    assert len(updated.destinations) == 1
    assert repo.find_by_id(journey.id).destinations == updated.destinations


def test_a_companion_with_read_permission_cannot_add_a_destination():
    repo, journey = _arrange(companion_permission=Permission.READ)
    handler = AddDestinationHandler(repo)

    with pytest.raises(NotPermitted):
        handler.execute(_command(journey.id, actor_id=COMPANION_ID), now=NOW)

    assert repo.find_by_id(journey.id).destinations == ()


def test_a_non_member_cannot_add_a_destination():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)

    with pytest.raises(NotPermitted):
        handler.execute(_command(journey.id, actor_id=NON_MEMBER_ID), now=NOW)

    assert repo.find_by_id(journey.id).destinations == ()


def test_an_unknown_journey_is_propagated_from_the_port():
    repo, _ = _arrange()
    handler = AddDestinationHandler(repo)

    with pytest.raises(JourneyNotFound):
        handler.execute(_command(uuid4()), now=NOW)


def test_local_domain_errors_are_propagated():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)

    with pytest.raises(InvalidDestinationName):
        handler.execute(_command(journey.id, name="   "), now=NOW)

    assert repo.find_by_id(journey.id).destinations == ()


def test_global_domain_errors_are_propagated():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)
    handler.execute(_command(journey.id), now=NOW)

    with pytest.raises(DestinationNameAlreadyExists):
        handler.execute(
            _command(
                journey.id,
                name="LISSABON",
                start_date=date(2030, 1, 5),
                end_date=date(2030, 1, 6),
            ),
            now=NOW,
        )

    assert len(repo.find_by_id(journey.id).destinations) == 1


def test_handler_uses_the_injected_moment():
    repo, journey = _arrange()
    handler = AddDestinationHandler(repo)

    updated = handler.execute(_command(journey.id), now=NOW)

    assert updated.events[-1].occurred_at == NOW
