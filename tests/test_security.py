from fastapi.testclient import TestClient

from app.main import app
from app.models import MAX_DESCRIPTION_LENGTH
from app.storage import storage

client = TestClient(app)


def test_description_over_limit_is_rejected():
    storage.clear()

    too_long = "x" * (MAX_DESCRIPTION_LENGTH + 1)
    response = client.post("/items", json={"title": "Подія", "description": too_long})

    assert response.status_code == 422
    assert client.get("/items").json() == []


def test_description_at_limit_is_accepted():
    storage.clear()

    at_limit = "x" * MAX_DESCRIPTION_LENGTH
    response = client.post("/items", json={"title": "Подія", "description": at_limit})

    assert response.status_code == 201
