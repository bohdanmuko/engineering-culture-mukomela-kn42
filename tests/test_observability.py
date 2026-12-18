"""Спостережуваність: рядок JSON на запит, рівні, X-Request-ID, лічильники, виняток."""

import ast
import json
import logging
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.observability import JsonFormatter, metrics, percentile

client = TestClient(app)
SRC_APP = Path(__file__).parent.parent / "src" / "app"
FIELDS = {"ts", "level", "event", "request_id", "method", "path", "status", "duration_ms"}


class ListHandler(logging.Handler):
    """Збирає рядки журналу вже розібраними з JSON."""

    def __init__(self) -> None:
        super().__init__()
        self.setFormatter(JsonFormatter())
        self.lines: list[dict] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(json.loads(self.format(record)))


@pytest.fixture
def logged():
    handler = ListHandler()
    logger = logging.getLogger("app")
    logger.addHandler(handler)
    yield handler.lines
    logger.removeHandler(handler)


@pytest.fixture(autouse=True)
def fresh_metrics():
    metrics.reset()


def request_lines(lines: list[dict]) -> list[dict]:
    return [line for line in lines if line["event"] == "request"]


def test_request_line_has_all_fields(logged):
    client.get("/health")

    (line,) = request_lines(logged)
    assert FIELDS <= set(line)
    assert line["level"] == "info"
    assert (line["method"], line["path"], line["status"]) == ("GET", "/health", 200)
    assert isinstance(line["duration_ms"], float)
    assert datetime.fromisoformat(line["ts"]).tzinfo is not None


def test_level_follows_status_code(logged):
    client.get("/items/987654")
    client.get("/items?sort=name")

    not_found, unprocessable = request_lines(logged)
    assert (not_found["status"], not_found["level"]) == (404, "warning")
    assert (unprocessable["status"], unprocessable["level"]) == (422, "warning")


def test_request_ids_differ_and_match_header(logged):
    first = client.get("/health")
    second = client.get("/health")

    ids = [line["request_id"] for line in request_lines(logged)]
    assert len(set(ids)) == 2
    assert [first.headers["X-Request-ID"], second.headers["X-Request-ID"]] == ids


def test_metrics_count_every_request_including_failed():
    client.get("/health")
    client.get("/items/987654")
    client.get("/items?sort=name")

    body = client.get("/metrics").json()

    assert body["requests_total"] == 3
    assert body["errors_total"] == 0
    assert body["status_codes"] == {"200": 1, "404": 1, "422": 1}
    assert body["duration_ms_p95"] >= 0


def test_unhandled_exception_is_logged_and_counted(logged):
    def boom() -> None:
        raise RuntimeError("зламано")

    app.add_api_route("/__boom", boom)
    try:
        with pytest.raises(RuntimeError):
            client.get("/__boom")
    finally:
        app.router.routes.pop()

    (line,) = request_lines(logged)
    assert (line["status"], line["level"], line["error"]) == (500, "error", "RuntimeError")
    snapshot = metrics.snapshot()
    assert snapshot["errors_total"] == 1
    assert snapshot["status_codes"] == {"500": 1}


def test_item_created_event_is_logged(logged):
    response = client.post("/items", json={"title": "Концерт у парку"})

    assert response.status_code == 201
    assert "item.created" in [line["event"] for line in logged]


def test_percentile_picks_nearest_rank():
    assert percentile([], 95) == 0.0
    assert percentile(list(range(1, 21)), 95) == 19


def test_p95_shows_the_slow_tail_that_the_mean_hides():
    for _ in range(90):
        metrics.record(200, 10)
    for _ in range(10):
        metrics.record(200, 2000)

    assert metrics.snapshot()["duration_ms_p95"] == 2000.0


def test_no_print_left_in_service_code():
    for path in SRC_APP.glob("**/*.py"):
        calls = [
            node
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "print"
        ]
        assert not calls, f"print у {path.name}"


def test_uvicorn_access_log_is_off():
    assert "access_log=False" in (SRC_APP / "__main__.py").read_text(encoding="utf-8")
