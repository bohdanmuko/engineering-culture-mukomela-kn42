from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def _seed() -> None:
    storage.clear()
    client.post("/items", json={"title": "Концерт джазу", "status": "new"})
    client.post("/items", json={"title": "КОНЦЕРТ рок-гурту", "status": "done"})
    client.post("/items", json={"title": "Виставка плакатів", "status": "new"})
    client.post("/items", json={"title": "Лекція про джаз", "status": "done"})


def _titles(**params: str) -> list[str]:
    return [item["title"] for item in client.get("/items", params=params).json()]


def test_search_ignores_letter_case():
    _seed()

    expected = ["Концерт джазу", "КОНЦЕРТ рок-гурту"]
    assert _titles(q="концерт") == expected
    assert _titles(q="КОНЦЕРТ") == expected
    assert _titles(q="кОнЦеРт") == expected


def test_search_matches_substring_inside_word():
    _seed()

    assert _titles(q="ставк") == ["Виставка плакатів"]


def test_search_works_together_with_status_filter():
    _seed()

    assert _titles(q="концерт", status="done") == ["КОНЦЕРТ рок-гурту"]


def test_search_without_matches_returns_empty_list():
    _seed()

    assert _titles(q="театр") == []


def test_empty_q_returns_full_list():
    _seed()

    assert len(_titles(q="")) == 4
