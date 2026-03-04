FROM python:3.12-bookworm

ENV PIP_NO_CACHE_DIR=1 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Poetry 2.x, чтобы работало с [project]
RUN pip install --upgrade pip && pip install "poetry>=2,<3"
RUN poetry config virtualenvs.create false

# Для кеша зависимостей
COPY pyproject.toml poetry.lock* ./

RUN poetry install --no-root --no-ansi

# Код
COPY . .

# Запуск backend (поправил импорт под твою структуру)
CMD ["bash", "-lc", "uvicorn backend.app.main:app --host 0.0.0.0 --port 8000"]