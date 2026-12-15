from fastapi.testclient import TestClient

from sqr.composition_root.app import create_app


def test_the_application_answers_a_health_probe():
    client = TestClient(create_app())

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}



def test_unknown_method_on_health_route_returns_method_not_allowed():
    client = TestClient(create_app())

    response = client.post("/api/health")

    assert response.status_code == 405


def test_an_unknown_path_answers_not_found():
    client = TestClient(create_app())

    response = client.get("/this-does-not-exist")

    assert response.status_code == 404
