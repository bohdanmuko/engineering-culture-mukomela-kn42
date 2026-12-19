# Runbook

Для того, у кого щось зламалось: тільки команди і очікуваний вивід.

## Як запустити

Локально з коду, з теки репозиторію:

```bash
APP_ENV=local make run
```

З реліз-образу, поточний реліз `v0.1.1`:

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.1
```

Сервіс слухає порт 8000. Без `APP_ENV` він не стартує і пише в лог, чому. Зупинити: Ctrl+C у тому ж терміналі, а якщо не зупиняється, `docker stop` з другого терміналу.

## Як перевірити, що сервіс живий

```bash
curl http://127.0.0.1:8000/health
```

Очікується `{"status":"ok","version":"0.1.1"}`. Якщо відповіді немає, перевірте, чи працює контейнер:

```bash
docker ps
```

Стан і лічильники:

```bash
curl -s http://127.0.0.1:8000/metrics
```

У відповіді `requests_total`, `errors_total`, `status_codes` і `duration_ms_p95`. Після перезапуску
сервісу лічильники рахуються з нуля. Перевірка з кодом виходу, де 0 означає живий, а не 0 ні:

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
```

## Де логи

Сервіс пише в стандартний вивід по одному рядку JSON на запит: `ts`, `level`, `event`,
`request_id`, `method`, `path`, `status`, `duration_ms`. З `make run` і з `docker run` без
перенаправлення лог видно в тому самому терміналі. Для контейнера, запущеного у фоні:

```bash
docker logs <ім'я або id контейнера>
```

Щоб шукати по логу, пишіть його у файл (`*.log` у git не потрапляє):

```bash
make run > service.log 2>&1
grep '"status": 5' service.log
grep '"level": "warning"' service.log
```

Перший `grep` знаходить відповіді 5xx, другий усі 4xx.

## Як відкотити реліз

Повний порядок, лог і час відкату 0.1.1 на 0.1.0 у [rollback.md](rollback.md). Команда, з якої відкат починається:

```bash
docker run --rm -p 8000:8000 ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.0
```

## Сервіс віддає 500

Приклад: `postmortems/2026-12-19-items-500.md`. Якщо вивід сервісу перенаправлено в інший файл, ніж `service.log`, підставте його.

Як побачити, що сервіс почав віддавати 500:

```bash
grep -c '"status": 500' service.log
curl -s http://127.0.0.1:8000/metrics
```

Як знайти початок і причину:

```bash
grep -m1 '"status": 500' service.log
grep -m1 -B8 -E '^[A-Za-z]+(Error|Exception)' service.log
```

Що зробити першим: відкотити останню зміну через гілку і pull request, хеш покаже `git log`:

```bash
git switch main && git pull
git --no-pager log --oneline -5
git switch -c fix/revert-last-change
git revert --no-edit ХЕШ_КОМІТУ
git push -u origin HEAD
```

Після злиття перезапустіть сервіс і переконайтесь, що аварію закрито (навантаження довше за півтори хвилини):

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000; echo $?
python3 tools/load.py --seconds 120
```
