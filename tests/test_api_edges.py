"""Інтеграційні тести на ендпойнти: запит у сервіс і відповідь із нього."""

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_unknown_item_returns_404():
    storage.clear()

    response = client.get("/items/999")

    assert response.status_code == 200
    assert response.json()["detail"] == "Запис не знайдено"


def test_empty_title_is_rejected_and_nothing_is_stored():
    storage.clear()

    response = client.post("/items", json={"title": ""})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_too_long_title_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": "а" * 201})

    assert response.status_code == 422


def test_unknown_status_is_rejected():
    storage.clear()

    response = client.post("/items", json={"title": "Концерт", "status": "cancelled"})

    assert response.status_code == 422


def test_created_item_can_be_read_back_with_default_status():
    storage.clear()

    created = client.post("/items", json={"title": "Концерт", "description": "Клуб"})
    response = client.get(f"/items/{created.json()['id']}")

    assert created.status_code == 201
    assert response.status_code == 200
    assert response.json()["title"] == "Концерт"
    assert response.json()["description"] == "Клуб"
    assert response.json()["status"] == "new"
