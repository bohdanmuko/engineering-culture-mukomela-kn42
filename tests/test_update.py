from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def create_event() -> dict:
    payload = {"title": "Концерт у дворі", "description": "Вхід вільний"}
    return client.post("/items", json=payload).json()


def test_partial_update_changes_only_sent_fields():
    storage.clear()
    event = create_event()

    response = client.patch(f"/items/{event['id']}", json={"status": "in_progress"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "in_progress"
    assert body["title"] == "Концерт у дворі"
    assert body["description"] == "Вхід вільний"
    assert client.get(f"/items/{event['id']}").json()["status"] == "in_progress"


def test_update_title_and_description():
    storage.clear()
    event = create_event()

    response = client.patch(
        f"/items/{event['id']}",
        json={"title": "Концерт на подвір'ї", "description": "Початок о 18:00"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Концерт на подвір'ї"
    assert response.json()["description"] == "Початок о 18:00"


def test_update_unknown_id_returns_404():
    storage.clear()

    response = client.patch("/items/999", json={"title": "Нова назва"})

    assert response.status_code == 404