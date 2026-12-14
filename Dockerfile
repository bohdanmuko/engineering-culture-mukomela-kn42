# Образ стартового сервісу афіші подій.
FROM python:3.12-slim

WORKDIR /app

# Змінні, без яких образ не працює: потрібен шлях до пакета в src/ і
# 0.0.0.0, щоб сервіс приймав з'єднання ззовні контейнера.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Залежності окремим шаром до коду: поки requirements.txt не змінився,
# цей шар береться з кешу.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# У образ потрапляє тільки код. Файла .env тут немає, конфігурація
# приходить через docker run -e.
COPY src/ ./src/

# Сервіс працює від звичайного користувача, а не від root.
RUN useradd --create-home --uid 1000 app && chown -R app:app /app
USER app

EXPOSE 8000
CMD ["python", "-m", "app"]