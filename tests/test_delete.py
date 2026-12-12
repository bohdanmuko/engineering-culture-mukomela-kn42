from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def create_event(title: str = "Вечір настільних ігор") -> int:
    return client.post("/items", json={"title": title}).json()["id"]


def test_delete_removes_event_from_list():
    storage.clear()
    event_id = create_event()

    response = client.delete(f"/items/{event_id}")

    assert response.status_code == 204
    assert client.get("/items").json() == []
    assert client.get(f"/items/{event_id}").status_code == 404


def test_repeated_delete_returns_404():
    storage.clear()
    event_id = create_event()
    client.delete(f"/items/{event_id}")

    response = client.delete(f"/items/{event_id}")

    assert response.status_code == 404
