"""HTTP-шар сервісу: ендпойнти афіші, /metrics і журнал кожного запиту."""

import logging
import time
import uuid
from collections.abc import Awaitable, Callable
from typing import Any

from fastapi import FastAPI, HTTPException, Request, Response

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus
from app.observability import configure_logging, log_event, log_request, metrics
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

# Логер налаштовується тут, при імпорті: `make run` піднімає застосунок в окремому
# процесі з автоперезапуском, і туди доходить лише те, що виконується при імпорті.
configure_logging()

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)

log_event(logging.INFO, "service.start", app_name=settings.app_name, app_env=settings.app_env)
app.include_router(summary_router)
app.include_router(reports_router)


def _elapsed_ms(started: float) -> float:
    return (time.perf_counter() - started) * 1000


@app.middleware("http")
async def observe_requests(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    """Один рядок JSON на запит, лічильники і заголовок X-Request-ID."""
    request_id = uuid.uuid4().hex[:8]
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        # Без цієї гілки падіння всередині ендпойнта проходить повз журнал і лічильники.
        log_request(request, request_id, 500, _elapsed_ms(started), error=type(exc).__name__)
        raise
    log_request(request, request_id, response.status_code, _elapsed_ms(started))
    response.headers["X-Request-ID"] = request_id
    return response


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/metrics")
def get_metrics() -> dict[str, Any]:
    """Лічильники запитів у пам'яті процесу. Після перезапуску рахуються з нуля."""
    return metrics.snapshot()


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
    q: str | None = None,
) -> list[Item]:
    field = sort.lstrip("-")
    if field != "created_at":
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")
    items = storage.list_all()
    if status is not None:
        items = [item for item in items if item.status == status]
    if q:
        needle = q.casefold()
        items = [item for item in items if needle in item.title.casefold()]
    return sorted(items, key=lambda item: item.created_at, reverse=sort.startswith("-"))


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event(logging.INFO, "item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> None:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    log_event(logging.INFO, "item.deleted", item_id=item_id)
