from datetime import date, datetime
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from sqr.composition_root.app import create_app
from sqr.journey_management.domain.journey.journey import Journey
from sqr.journey_management.infrastructure.persistence.in_memory.journey_repository import (
    InMemoryJourneyRepository,
)

NOW = datetime(2026, 12, 1, 10, 0)
USER_ID = UUID("11111111-1111-1111-1111-111111111111")  # stub: the acting user


def test_get_journey_returns_the_read_model_of_a_seeded_journey():
    repo = InMemoryJourneyRepository()
    journey = Journey.create(
        title="Lissabon",
        start_date=date(2030, 1, 1),
        end_date=date(2030, 1, 5),
        now=NOW,
        user_id=USER_ID,
    )
    repo.save(journey)
    app = create_app()
    app.state.journey_repository = repo
    client = TestClient(app)

    response = client.get(f"/api/journey_management/get_journey/{journey.id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": str(journey.id),
        "title": "Lissabon",
        "start_date": "2030-01-01",
        "end_date": "2030-01-05",
        "owner_user_id": str(USER_ID),
        "companions": [
            {
                "user_id": str(USER_ID),
                "role": "OWNER",
                "permission": "write",
            }
        ],
    }


def test_an_unknown_journey_id_answers_not_found():
    client = TestClient(create_app())

    response = client.get(f"/api/journey_management/get_journey/{uuid4()}")

    assert response.status_code == 404
