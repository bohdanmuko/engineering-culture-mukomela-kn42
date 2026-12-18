"""Перевірка доступності: python3 tools/healthcheck.py http://127.0.0.1:8000

Стукає в `/health` сервісу (шлях дописується сам). Виходить з кодом 0, якщо відповідь
200, і з ненульовим кодом в усіх інших випадках: інший код відповіді, ніхто не слухає
порт, таймаут, неправильна адреса.
"""

import http.client
import sys
import urllib.error
import urllib.request

TIMEOUT_SECONDS = 3


def check(base_url: str, timeout: float = TIMEOUT_SECONDS) -> tuple[bool, str]:
    """Повертає (чи живий, рядок для людини). Сама ніколи не падає з трасуванням."""
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            if response.status == 200:
                return True, f"{url}: 200"
            return False, f"{url}: код {response.status}"
    except urllib.error.HTTPError as exc:
        return False, f"{url}: код {exc.code}"
    except (OSError, http.client.HTTPException, ValueError) as exc:
        return False, f"{url}: недоступний ({exc})"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Використання: python3 tools/healthcheck.py <адреса сервісу>", file=sys.stderr)
        return 2
    alive, message = check(argv[1])
    print(message)
    return 0 if alive else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
