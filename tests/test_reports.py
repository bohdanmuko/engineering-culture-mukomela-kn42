import csv
import io

import pytest
from fastapi.testclient import TestClient

from app import reports
from app.main import app
from app.storage import storage

client = TestClient(app)


@pytest.fixture(autouse=True)
def export_dir(tmp_path, monkeypatch):
    """Експорт пише у тимчасову теку, тож тести не лишають файлів у репозиторії."""
    target = tmp_path / "exports"
    monkeypatch.setattr(reports, "EXPORT_DIR", str(target))
    return target


def _parse(text: str) -> list[list[str]]:
    return list(csv.reader(io.StringIO(text)))


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_every_item():
    storage.clear()
    titles = ["Концерт", "Виставка", "Лекція"]
    for title in titles:
        client.post("/items", json={"title": title})

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    rows = _parse(response.text)
    assert [row[1] for row in rows[1:]] == titles


def test_export_escapes_commas_and_quotes():
    storage.clear()
    client.post("/items", json={"title": 'Джаз, "live"'})

    rows = _parse(client.get("/reports/export.csv").text)

    assert rows[1][1] == 'Джаз, "live"'


def test_export_of_empty_storage_has_only_header():
    storage.clear()

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert _parse(response.text) == [["id", "title", "status", "created_at"]]


def test_export_keeps_copy_in_export_dir(export_dir):
    storage.clear()
    client.post("/items", json={"title": "Концерт"})

    response = client.get("/reports/export.csv", params={"filename": "afisha.csv"})

    assert response.status_code == 200
    assert (export_dir / "afisha.csv").read_bytes().decode("utf-8") == response.text


@pytest.mark.parametrize(
    "filename",
    ["../escaped.csv", "..", ".", "a/b.csv", "..\\escaped.csv", "", "x" * 101],
)
def test_export_rejects_unsafe_filename(filename, tmp_path):
    storage.clear()

    response = client.get("/reports/export.csv", params={"filename": filename})

    assert response.status_code == 400
    assert not (tmp_path / "escaped.csv").exists()


def test_export_rejects_absolute_path(tmp_path):
    storage.clear()
    outside = tmp_path / "outside.csv"

    response = client.get("/reports/export.csv", params={"filename": str(outside)})

    assert response.status_code == 400
    assert not outside.exists()
