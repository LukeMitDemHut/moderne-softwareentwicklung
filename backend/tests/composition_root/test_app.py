from fastapi.testclient import TestClient

from sqr.composition_root.app import create_app


def test_the_application_answers_a_health_probe():
    client = TestClient(create_app())

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
