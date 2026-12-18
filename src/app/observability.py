"""Журнал запитів і лічильники: один рядок JSON на запит, числа на /metrics."""

import json
import logging
import math
import sys
from collections import Counter, deque
from datetime import UTC, datetime
from threading import Lock
from typing import Any

from fastapi import Request

LOGGER_NAME = "app"
# Скільки останніх тривалостей пам'ятаємо для p95. Без межі список ріс би вічно.
DURATION_WINDOW = 10_000

logger = logging.getLogger(LOGGER_NAME)


class JsonFormatter(logging.Formatter):
    """Перетворює запис журналу на один рядок JSON з іменованими полями."""

    def format(self, record: logging.LogRecord) -> str:
        line: dict[str, Any] = {
            "ts": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname.lower(),
            "event": record.getMessage(),
        }
        line.update(getattr(record, "fields", {}))
        return json.dumps(line)


class _StdoutHandler(logging.StreamHandler):
    """Пише в поточний sys.stdout, а не в той, що був у момент імпорту (важливо для pytest)."""

    def __init__(self) -> None:
        logging.Handler.__init__(self)

    @property
    def stream(self):
        return sys.stdout


def configure_logging() -> None:
    """Підключає JSON-обробник до логера `app`. Повторний виклик нічого не змінює."""
    if logger.handlers:
        return
    handler = _StdoutHandler()
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def log_event(level: int, event: str, **fields: Any) -> None:
    logger.log(level, event, extra={"fields": fields})


def level_for(status: int) -> int:
    """Рівень запису за кодом відповіді: до 400 info, від 400 warning, від 500 error."""
    if status >= 500:
        return logging.ERROR
    if status >= 400:
        return logging.WARNING
    return logging.INFO


def percentile(sorted_values: list[float], p: float) -> float:
    """Значення, нижче за яке (включно) лягли p відсотків. На порожньому списку нуль."""
    if not sorted_values:
        return 0.0
    rank = math.ceil(p / 100 * len(sorted_values))
    return round(sorted_values[max(rank, 1) - 1], 2)


class Metrics:
    """Лічильники в пам'яті процесу. Після перезапуску сервісу починаються з нуля."""

    def __init__(self) -> None:
        self._lock = Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._requests = 0
            self._errors = 0
            self._codes: Counter[int] = Counter()
            self._durations: deque[float] = deque(maxlen=DURATION_WINDOW)

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._requests += 1
            if status >= 500:
                self._errors += 1
            self._codes[status] += 1
            self._durations.append(duration_ms)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            durations = sorted(self._durations)
            return {
                "requests_total": self._requests,
                "errors_total": self._errors,
                "status_codes": {str(code): n for code, n in sorted(self._codes.items())},
                "duration_ms_p95": percentile(durations, 95),
            }


metrics = Metrics()


def log_request(
    request: Request, request_id: str, status: int, duration_ms: float, **extra: Any
) -> None:
    """Рахує запит і пише про нього один рядок. Викликається і на успіх, і на виняток."""
    metrics.record(status, duration_ms)
    log_event(
        level_for(status),
        "request",
        request_id=request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=round(duration_ms, 2),
        **extra,
    )
