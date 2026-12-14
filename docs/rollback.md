# Відкат 0.1.1 на 0.1.0

## Що сталось

Образ `v0.1.1` не стартує, бо в цій версії змінна оточення `APP_ENV` стала
обов'язковою, а команда запуску її не передавала. Запускав так, як і 0.1.0,
змінивши лише тег (час початку 16:51:43):

```bash
docker run --rm -p 8000:8000 ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.1
```

Лог дослівно:

```
Стартує Starter Service, оточення 
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/site-packages/fastapi/routing.py", line 265, in merged_lifespan
    async with nested_context(app) as maybe_nested_state:
               ^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

## Як зрозуміли

З рядка `RuntimeError: Змінна оточення APP_ENV не задана...` в кінці логу.
Контейнер завершився за кілька секунд, причину було видно одразу.

## Що зробили

Спершу повернули робочу версію, розбиратись почали потім:

```bash
docker run -d --rm --name svc -p 8000:8000 ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.0
curl -s http://127.0.0.1:8000/health
```

Відповідь: `{"status":"ok","version":"0.1.0"}`. Від першого запуску 0.1.1
(16:51:43) до зеленого `/health` на 0.1.0 (16:52:59) минуло 1 хв 16 с,
тобто трохи більше хвилини, і це разом із завантаженням образу.

## Що далі

0.1.1 запускається правильно, якщо передати змінну оточення:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.1
```

Перевірив: `/health` відповідає `{"status":"ok","version":"0.1.1"}`. Це той
самий образ, який падав, змінилась лише конфігурація. У README тепер стоїть
саме ця команда, з `v0.1.1` і `-e APP_ENV=production`.

## Що зробили б інакше

Тести і CI були зеленими, бо вони не піднімають застосунок, тому падіння
побачили лише при запуску контейнера. У job `build` варто запускати зібраний
образ і перевіряти `/health` до того, як ставити тег. Крім того, у release
notes для 0.1.1 про нову обов'язкову змінну має бути сказано першим рядком,
бо для того, хто оновлюється, ця зміна зламала запуск.