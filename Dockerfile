FROM python:3.12-slim

ENV PIP_NO_CACHE_DIR=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Копируем requirements.txt для Backend
COPY requirements-backend.txt ./requirements.txt

# Устанавливаем зависимости для Backend
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код Backend
COPY backend ./backend

# Запуск Backend
CMD ["bash", "-lc", "uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]