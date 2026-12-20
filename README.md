[![CI](https://github.com/bohdanmuko/engineering-culture-mukomela-kn42/actions/workflows/ci.yml/badge.svg)](https://github.com/bohdanmuko/engineering-culture-mukomela-kn42/actions/workflows/ci.yml)

# Афіша подій

## Призначення

Невеликий веб-сервіс для ведення афіші подій. Організатор заводить подію як
чернетку, анонсує її, а після проведення позначає як таку, що відбулась.
Відвідувач бачить, які події вже анонсовані, і може відкрити будь-яку з них за
номером. Усі дані в сервісі вигадані: реальних заходів, людей і місць тут немає.

Подія має назву, опис, дату створення і статус: `new` (чернетка),
`in_progress` (анонсована) або `done` (відбулась).

## Вимоги

Python 3.12 або новіший і `make`. Або GitHub Codespaces: тоді нічого
встановлювати не треба.

## Запуск

```bash
git clone https://github.com/bohdanmuko/engineering-culture-mukomela-kn42.git
cd engineering-culture-mukomela-kn42
APP_ENV=local make run
```

Змінна `APP_ENV` обов'язкова: без неї сервіс не стартує і пише, чого йому бракує.
Перший запуск створить `.venv` і поставить залежності, це займає хвилину. Сервіс
живе на http://127.0.0.1:8000, документація API на http://127.0.0.1:8000/docs.
`make run` тримає термінал зайнятим, тому перевіряйте з другого вікна:

```bash
curl http://127.0.0.1:8000/health
```

Відповідь: `{"status":"ok","version":"0.1.1"}`.

У Codespaces натисніть на сторінці репозиторію «Code», вкладку «Codespaces»,
«Create codespace on main» і виконайте ті самі команди в терміналі.

## Ендпойнти

| Метод і шлях | Що робить |
| --- | --- |
| `GET /health` | перевірка живості |
| `GET /items` | список подій; параметри `status`, `q` (пошук за словом із назви) і `sort` (`created_at` або `-created_at`) |
| `POST /items` | створити подію |
| `GET /items/{id}` | прочитати подію |
| `DELETE /items/{id}` | видалити подію: 204, а для неіснуючого `id` 404 |
| `GET /metrics` | лічильники запитів у пам'яті процесу |
| `GET /summary` | текстове зведення для розсилки, потрібен заголовок `X-Internal-Key` |
| `GET /reports/summary` | кількість подій за статусами |
| `GET /reports/export.csv` | CSV-експорт подій |

## Конфігурація

Скопіюйте `.env.example` у `.env` і заповніть значення. Порожнє значення означає
«взяти те, що зашите в `src/app/config.py`», крім `APP_ENV`: у нього значення за
замовчуванням немає. Файл `.env` у git не потрапляє.

| Змінна | Що робить | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | назва сервісу в документації API | `Starter Service` |
| `APP_ENV` | назва оточення, обов'язкова, наприклад `local` | немає |
| `APP_HOST` | адреса, на якій слухає сервіс | `127.0.0.1` |
| `APP_PORT` | порт сервісу | `8000` |
| `APP_LOG_LEVEL` | рівень логів | `info` |
| `APP_RELOAD` | автоперезапуск при зміні коду, `1` або `0` | `0` |
| `INTERNAL_API_KEY` | ключ для `GET /summary`; без нього зведення вимкнене і дає 503 | немає |

## Тести

```bash
make test
make lint
```

Обидві команди мають бути зеленими на свіжому клоні.

## Команди Makefile

```
make lint    статичні перевірки коду
make test    тести
make run     підняти сервіс локально
make build   зібрати образ
```

## Карта репозиторію

```
src/app/            код сервісу: main.py, models.py, storage.py, config.py
tests/              тести сервісу
legacy/pricing.py   успадкований модуль і тести до нього
backlog.md          фічі з критеріями приймання
CONTRIBUTING.md     робоча угода: гілки, коміти, PR, Definition of Done
.env.example        перелік змінних оточення без значень
```

## Запуск з релізу

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/bohdanmuko/engineering-culture-mukomela-kn42:v0.1.1
```

## Документація

Усі документи лежать у теці [docs](docs/): runbook, модель загроз, SLO, ADR,
постмортеми, ретро. Те саме зібране на сайті документації:
https://bohdanmuko.github.io/engineering-culture-mukomela-kn42/
