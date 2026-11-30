from fastapi.testclient import TestClient

from app.main import create_app


def test_health_and_vehicle_endpoints(tmp_path):
    app = create_app(tmp_path / "test.db")

    with TestClient(app) as client:
        health = client.get("/health")
        created = client.post(
            "/vehicles",
            json={"make": "Toyota", "model": "Corolla", "year": 2020},
        )
        listed = client.get("/vehicles")
        retrieved = client.get("/vehicles/1")

    assert health.status_code == 200
    assert health.json() == {"status": "ok"}
    assert created.status_code == 201
    assert created.json() == {
        "id": 1,
        "make": "Toyota",
        "model": "Corolla",
        "year": 2020,
    }
    assert listed.json() == [created.json()]
    assert retrieved.json() == created.json()
