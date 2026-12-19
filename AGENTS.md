# AGENTS.md

## Проєкт

Сервіс «афіша подій» на FastAPI: код у `src/app/` (`main.py`, `models.py`, `storage.py`), тести в `tests/`, документація в `docs/`, допоміжні скрипти в `tools/`. Дані вигадані й живуть у пам'яті процесу.

## Команди

`make install`, `make lint`, `make test`, `make run`, `make build`, `make clean`. Перед комітом: `make lint && make test`, обидві команди мають бути зелені.

## Правила

- `main` захищений: зміни тільки через pull request, обов'язкові перевірки `lint` і `test`, злиття тільки Squash and merge, історія лінійна.
- Гілки `type/slug` (`feat/`, `fix/`, `docs/`, `test/`, `refactor/`, `chore/`), коміти за Conventional Commits: `feat`, `fix`, `docs`, `test`, `refactor`, `style`, `ci`, `chore`.
- Нова логіка йде разом із тестом у `tests/`. Наявні тести не вимикати, не позначати `skip` і не послаблювати перевірки в них: якщо тест заважає, проблема в коді, а не в тесті.
- Не чіпати `.env`, секрети (secrets) і `.github/workflows` без окремого pull request. Не комітити `.env` і `*.log`, не писати ключів і справжніх даних у файли репозиторію.
- У кожному pull request: `Closes #N` і чесний рядок `AI:` про те, що саме і як зробив асистент.

## Як працювати

Спочатку план у відповіді, потім код. Малий diff, одна зміна на pull request. Якщо щось незрозуміло, спитай, не вигадуй. Після змін запусти `make lint && make test` і покажи результат.
