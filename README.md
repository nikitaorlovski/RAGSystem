# RAG Bot — Интеллектуальная система поиска по документам

Telegram-бот с RAG (Retrieval-Augmented Generation) для семантического поиска по документам с использованием FastAPI, PostgreSQL с pgvector и Mistral AI.

**Автор:** Nikita Orlovsky (orlovski15555@gmail.com)
**Версия:** 0.1.0

## Описание

RAG Bot — это система, которая позволяет администраторам загружать документы (PDF, DOCX, TXT, MD, XLSX, CSV, HTML, PPTX), а пользователям задавать вопросы на естественном языке. Бот отвечает строго на основе загруженных документов, указывая источники для каждого ответа.

### Основные возможности

- **Семантический поиск** — ответы формируются на основе релевантных фрагментов из документов с помощью векторного поиска
- **Поддержка множества форматов** — PDF, DOCX, TXT, MD, XLSX, CSV, HTML, PPTX
- **Telegram интерфейс** — удобное взаимодействие через Telegram-бот
- **Административная панель** — управление пользователями, документами и рассылка уведомлений
- **Векторный поиск** — pgvector в PostgreSQL для хранения и поиска эмбеддингов
- **Автоматическая регистрация** — пользователи регистрируются автоматически при первом взаимодействии

## Архитектура

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│  Telegram    │◄─────►│  Backend     │◄─────►│  PostgreSQL  │
│  Bot         │       │  FastAPI     │       │  + pgvector  │
│  (Aiogram)   │       │  Uvicorn     │       │              │
└──────────────┘       └──────┬───────┘       └──────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
        ┌─────┴─────┐  ┌─────┴─────┐  ┌─────┴─────┐
        │  Upload   │  │   RAG     │  │  Vector   │
        │ Documents │  │  Query    │  │  Store    │
        └───────────┘  └───────────┘  └───────────┘
              │               │
        ┌─────┴─────┐  ┌─────┴─────┐
        │ Ingestion │  │  Mistral  │
        │ Pipeline  │  │    AI     │
        └───────────┘  └───────────┘
```

### Компоненты системы

1. **Telegram Bot (Aiogram 3.x)** — обработка команд, загрузка документов, вопросы пользователей
2. **Backend (FastAPI)** — REST API, бизнес-логика, аутентификация
3. **RAG Pipeline** — обработка документов, чанкинг, эмбеддинги, поиск
4. **Database (PostgreSQL + pgvector)** — хранение пользователей, документов и векторных эмбеддингов

## Технологический стек

| Компонент | Технология | Версия |
|----------|------------|--------|
| Язык программирования | Python | 3.12+ |
| Web-фреймворк | FastAPI | 0.125+ |
| ASGI-сервер | Uvicorn | 0.41+ |
| ORM | SQLAlchemy (async) | 2.0+ |
| База данных | PostgreSQL | 16 |
| Векторное расширение | pgvector | 0.7+ |
| Telegram-бот | Aiogram | 3.x |
| ML Framework | LangChain | 1.x |
| LLM | Mistral AI | mistral-medium-2508 / mistral-small-2506 |
| Document Processing | Docling | 2.65+ |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | 5.2+ |
| Менеджер зависимостей | Poetry | 2.0+ |
| Контейнеризация | Docker + Docker Compose | — |

## Структура проекта

```
RAG/
├── backend/
│   └── app/
│       ├── main.py                    # Точка входа приложения
│       ├── api/
│       │   ├── ask.py                 # POST /ask/ — RAG запрос
│       │   ├── upload_file.py         # POST /upload/ — загрузка документов
│       │   ├── documents.py           # Управление документами
│       │   ├── users.py              # Управление пользователями
│       │   ├── admin.py              # Администрирование
│       │   ├── deps.py               # Dependency injection
│       │   └── schemas.py            # Pydantic схемы
│       ├── core/
│       │   └── config.py             # Конфигурация
│       ├── db/
│       │   ├── database.py           # Подключение к БД
│       │   └── models.py             # SQLAlchemy модели
│       ├── ingestion/
│       │   ├── ingest.py             # Основной orchestrator
│       │   ├── document_loader.py    # Загрузка текстовых файлов
│       │   ├── hybrid_chunker.py     # Docling HybridChunker
│       │   ├── table_pipeline.py     # Извлечение таблиц
│       │   ├── text_splitter.py      # Чанкинг текстовых файлов
│       │   ├── embeddings.py         # Модель эмбеддингов
│       │   ├── vector_store.py       # Async wrapper для векторов
│       │   └── pg_vector_store.py    # PGVector store
│       ├── rag/
│       │   ├── rag_query.py          # Поиск похожих чанков
│       │   └── get_answer.py         # Генерация ответа LLM
│       ├── repositories/
│       │   ├── users.py              # UserRepository
│       │   └── documents.py          # DocumentRepository
│       └── services/
│           └── auth.py               # AuthService
├── bot/
│   ├── bot.py                        # Точка входа бота
│   └── handlers/
│       ├── file_handler.py           # Загрузка файлов и вопросы
│       ├── admin_handler.py          # Админ-команды
│       └── help_handler.py           # /start, /help, /admin_help
├── storage/
│   └── raw/                          # Хранилище загруженных документов
├── docker/
│   └── postgres/
│       └── init.sql                  # Инициализация PostgreSQL
├── docker-compose.yml                # Docker Compose (3 сервиса)
├── Dockerfile                        # Backend контейнер
├── Dockerfile.bot                    # Bot контейнер
├── .dockerignore                     # Исключения для Docker
├── .env                              # Переменные окружения
├── pyproject.toml                    # Poetry зависимости
├── poetry.toml                       # Poetry конфигурация
├── poetry.lock                       # Зафиксированные версии
├── requirements-backend.txt          # Pip зависимости backend
└── requirements-bot.txt              # Pip зависимости bot
```

## Установка

### Требования

- Python 3.12+
- PostgreSQL 16+ с расширением pgvector
- Docker и Docker Compose (опционально)
- Telegram Bot Token
- Mistral AI API Key

### Через Docker Compose (рекомендуется)

```bash
# Клонировать репозиторий
git clone <repo-url>
cd RAG

# Настроить переменные окружения
# Отредактировать .env с вашими значениями

# Запустить все сервисы
docker-compose up -d
```

Запускаются 3 контейнера:
- `rag_postgres_new` — PostgreSQL 16 с pgvector (порт 5432)
- `rag_backend_new` — FastAPI backend (порт 8000)
- `rag_bot_new` — Telegram bot

### Через Poetry

```bash
# Установить зависимости
poetry install

# Запустить бэкенд
poetry run uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Запустить бота (в отдельном терминале)
poetry run python -m bot.bot
```

### Ручная установка

```bash
# Создать виртуальное окружение
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# Установить зависимости
pip install -r requirements-backend.txt
pip install -r requirements-bot.txt

# Настроить PostgreSQL
# CREATE DATABASE ragdb;
# CREATE EXTENSION vector;

# Настроить переменные окружения
# Отредактировать .env

# Запустить бэкенд
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Запустить бота (в отдельном терминале)
python -m bot.bot
```

## Конфигурация

Создайте файл `.env` со следующими переменными:

| Переменная | Описание | Пример |
|-----------|----------|--------|
| `TG_TOKEN` | Telegram Bot Token | `7950552832:AAHL_...` |
| `BACKEND_URL` | URL бэкенда | `http://127.0.0.1:8000` |
| `MISTRAL_API_KEY` | API ключ Mistral AI | `gdXLVEdLKt2K...` |
| `DATABASE_URL` | Строка подключения PostgreSQL | `postgresql+asyncpg://user:pass@localhost:5432/ragdb` |
| `ADMIN_TG_IDS` | Telegram ID администраторов (через запятую) | `1308644440` |
| `TOP_K` | Количество чанков для поиска | `20` |
| `OLLAMA_EMBED_MODEL` | Модель эмбеддингов | `nomic-embed-text` |
| `OLLAMA_LLM_MODEL` | Модель LLM | `mistral-medium-2508` |
| `CHUNK_SIZE` | Размер чанка | `1000` |
| `CHUNK_OVERLAP` | Перекрытие чанков | `200` |

```env
# Telegram
TG_TOKEN=your_telegram_bot_token

# Backend
BACKEND_URL=http://127.0.0.1:8000

# Mistral AI
MISTRAL_API_KEY=your_mistral_api_key

# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/ragdb

# Admin (TG ID первого админа)
ADMIN_TG_IDS=your_telegram_user_id

# RAG Configuration
TOP_K=20
OLLAMA_EMBED_MODEL=nomic-embed-text
OLLAMA_LLM_MODEL=mistral-medium-2508
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
```

> **Важно:** Файл `.env` содержит чувствительные данные (токены, API ключи). Не коммитьте его в репозиторий.

## API Endpoints

### Пользователи

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| POST | `/users/register` | Регистрация пользователя | Все |
| POST | `/users/` | Список всех пользователей | Админ |
| POST | `/users/admins` | Список администраторов | Админ |
| PATCH | `/users/{user_id}/role` | Изменить роль пользователя | Админ |
| PATCH | `/users/by-username/{username}/role` | Изменить роль по username | Админ |

### Документы

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| POST | `/upload/` | Загрузить документ | Админ |
| POST | `/documents/` | Список документов | Админ |
| GET | `/documents/{doc_id}` | Получить информацию о документе | Админ |
| POST | `/documents/{doc_id}/delete` | Удалить документ | Админ |

### RAG Query

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| POST | `/ask/` | Задать вопрос | Все |

### Администрирование

| Метод | Endpoint | Описание | Доступ |
|-------|----------|----------|--------|
| POST | `/admin/register` | Регистрация (echo) | Все |
| POST | `/admin/admin_list` | Список администраторов | Админ |
| POST | `/admin/add_admin` | Назначить админа по TG ID | Админ |
| POST | `/admin/add_admin_by_username` | Назначить админа по username | Админ |
| POST | `/admin/remove_admin` | Снять админа | Админ |
| POST | `/admin/users_for_notify` | Получить пользователей для рассылки | Админ |

## Telegram Bot Commands

### Пользовательские команды

| Команда | Описание |
|---------|----------|
| `/start` | Зарегистрироваться в системе |
| `/help` | Показать справку |
| Текстовое сообщение | Задать вопрос боту |
| Документ (файл) | Загрузить документ (только админ) |

### Административные команды

| Команда | Описание |
|---------|----------|
| `/admin_help` | Справка по администрированию |
| `/admin_list` | Список администраторов с UI управления |
| `/add_admin @username` | Назначить администратора |
| `/notify <текст>` | Отправить уведомление всем пользователям |
| `/documents` | Список загруженных документов с UI управления |

## База данных

### Таблицы

**users** — Пользователи
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    tg_id BIGINT UNIQUE NOT NULL,
    username VARCHAR(64),
    first_name VARCHAR(128),
    last_name VARCHAR(128),
    role VARCHAR(16) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

**documents** — Документы
```sql
CREATE TABLE documents (
    id BIGSERIAL PRIMARY KEY,
    owner_user_id BIGINT REFERENCES users(id) ON DELETE RESTRICT,
    filename TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    status VARCHAR(32) DEFAULT 'indexed',
    error TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

**langchain_pg_collection** — Коллекции эмбеддингов
```sql
CREATE TABLE langchain_pg_collection (
    uuid UUID PRIMARY KEY,
    name VARCHAR NOT NULL UNIQUE,
    cmetadata JSONB
);
```

**langchain_pg_embedding** — Векторы и чанки документов
```sql
CREATE TABLE langchain_pg_embedding (
    id VARCHAR PRIMARY KEY,
    collection_id UUID REFERENCES langchain_pg_collection(uuid),
    embedding vector(384),
    document VARCHAR,
    cmetadata JSONB,
    fts_vector tsvector
);
```

> **Примечание:** Таблицы `users` и `documents` создаются SQLAlchemy через `Base.metadata.create_all()`. Таблицы `langchain_pg_collection` и `langchain_pg_embedding` (включая колонку `fts_vector`) создаются автоматически при запуске приложения через SQL-скрипты в lifespan. Миграции не используются.

## RAG Pipeline

### Общая схема

```
Загрузка документа
       │
       ▼
┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│  Парсинг файла   │ ──▶ │    Чанкинг      │ ──▶ │   Эмбеддинги     │
│  (Docling/Loader)│     │ (HybridChunker) │     │ (MiniLM-L6-v2)   │
└──────────────────┘     └─────────────────┘     └────────┬────────┘
                                                            │
                           ┌────────────────────────────────┘
                           ▼
                    ┌─────────────────┐     ┌─────────────────┐
                    │  PGVector       │     │     FTS         │
                    │  (vector+BM25) │     │   (tsvector)    │
                    └────────┬────────┘     └────────┬────────┘
                             │                      │
                             └──────────┬───────────┘
                                        ▼
                              ┌─────────────────┐
                              │   RRF Fusion    │
                              │ (объединение)   │
                              └────────┬────────┘
                                        │
┌──────────────────┐                    ▼
│  Промпт + LLM   │ ◀────  Контекст из чанков
│  (Mistral AI)    │
└────────┬─────────┘
         │
         ▼
    ┌─────────────┐
    │   Ответ     │
    │ пользователю│
    └─────────────┘
```

---

## Этап 1: Загрузка документа

### Через Telegram-бот

1. Администратор отправляет файл боту (документ)
2. Бот проверяет, что отправитель — администратор
3. Файл скачивается в `storage/raw/{filename}`
4. Отправляется на бэкенд (`POST /upload/`)

### Через API напрямую

```bash
curl -X POST http://localhost:8000/upload/ \
  -F "file=@document.pdf" \
  -F "user_id=1308644440" \
  -F "username=admin"
```

### Проверки при загрузке

| Проверка | Что происходит при ошибке |
|----------|--------------------------|
| Расширение файла | HTTP 400: `Неподдерживаемый тип файла` |
| Файл уже существует | HTTP 400: `Документ с таким именем уже загружен` |
| Пользователь — админ | HTTP 403: `Загрузка документов доступна только администратору` |

---

## Этап 2: Парсинг документа

Система определяет тип файла и выбирает соответствующий парсер.

### Текстовые файлы (.txt, .md)

```
backend/app/ingestion/document_loader.py
```

Используется **LangChain TextLoader** с автоопределением кодировки:
- Пробует `utf-8`, `utf-8-sig`, `cp1251`, `utf-16`
- Если не удалось — берёт первую успешную

```python
def load_document(path: str) -> list[Document]:
    loader = TextLoader(path, autodetect_encoding=True)
    return loader.load()
```

### Структурированные файлы (.pdf, .docx, .html, .pptx, .xlsx)

```
backend/app/ingestion/ingest.py
```

Используется **Docling DocumentConverter**:

```python
converter = DocumentConverter()
result = converter.convert(path)
doc = result.document
```

Docling автоматически:
- Извлекает текст из PDF (включая текстовый слой)
- Парсит DOCX, HTML, PPTX, Excel
- Распознаёт таблицы и изображения
- Сохраняет метаинформацию (номера страниц, позиции)

### OCR для сканов

Если PDF содержит изображения (сканы страниц), Docling автоматически активирует **RapidOCR (PP-OCRv4)**:

```
[INFO] [RapidOCR] Using engine_name: torch
[INFO] [RapidOCR] Download size: 13.83MB
```

OCR модели скачиваются при первом использовании (~40 MB суммарно).

---

## Этап 3: Чанкинг (разбиение на фрагменты)

Документ разбивается на небольшие фрагменты для оптимального поиска и контекста.

### Текстовые файлы

```
backend/app/ingestion/text_splitter.py
```

Используется **semantic chunking** — разбиение по абзацам с сохранением смысловых блоков:

```python
def split_document(docs: list[Document]) -> list[Document]:
    # SemanticTextSplitter с overlap для сохранения контекста
    splitter = SemanticTextSplitter(...)
    return splitter.split_documents(docs)
```

Параметры (из `.env`):
- `CHUNK_SIZE=1000` — целевой размер чанка
- `CHUNK_OVERLAP=200` — перекрытие между чанками (чтобы контекст не терялся на границах)

### Структурированные файлы

```
backend/app/ingestion/hybrid_chunker.py
```

**Docling HybridChunker** — интеллектуальное разбиение с учётом структуры документа:

```python
def hybrid_chunk_document(doc, source: str) -> list[Document]:
    # Токен-ориентированный чанкинг, макс. 512 токенов на чанк
    # Сохраняет метаданные: source, page, chunk_index
```

Гибридный чанкер:
- Учитывает границы параграфов и секций
- Не разрывает таблицы (по возможности)
- Ограничивает размер чанка токенами (для LLM limits)

### Таблицы

```
backend/app/ingestion/table_pipeline.py
```

Таблицы извлекаются **построчно** как отдельные записи:

```python
def table_to_records(table, source: str) -> list[Document]:
    # Каждая строка таблицы → отдельный чанк с метаданными
```

---

## Этап 4: Генерация эмбеддингов

```
backend/app/ingestion/embeddings.py
```

Каждый чанк преобразуется в вектор (embedding) с помощью модели **all-MiniLM-L6-v2**:

```python
def get_embedding_function():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
```

**Характеристики модели:**
| Параметр | Значение |
|----------|----------|
| Размерность | 384 |
| Модель | all-MiniLM-L6-v2 |
| Макс. токенов | 512 |
| Скорость | ~2000 docs/sec |

Эмбеддинг-функция создаётся один раз при запуске и переиспользуется.

---

## Этап 5: Хранение в PGVector

### Таблица `langchain_pg_embedding`

```sql
CREATE TABLE langchain_pg_embedding (
    id VARCHAR PRIMARY KEY,
    collection_id UUID REFERENCES langchain_pg_collection(uuid),
    embedding vector(384),
    document VARCHAR,
    cmetadata JSONB,
    fts_vector tsvector
);
```

### Добавление чанков

```
backend/app/ingestion/vector_store.py
backend/app/ingestion/pg_vector_store.py
```

```python
def add_to_vector_store(chunks) -> None:
    # Каждому чанку назначается ID вида: "filename:page:chunk_id"
    # source_ref = "README.md:0:4"
    db.add_documents(documents=chunks, ids=ids)
```

### Асинхронная индексация

Обработка документа выполняется в `ThreadPoolExecutor`, **не блокируя** API:

```python
loop = asyncio.get_event_loop()
success, error = await loop.run_in_executor(_executor, _run_ingestion)
```

Это позволяет одновременно:
- Загружать документы
- Искать в уже индексированных
- Выполнять другие API-запросы

---

## Этап 6: Полнотекстовый поиск (FTS)

### Автоматическая настройка при старте

При запуске приложения (`lifespan` в `main.py`):

```sql
-- 1. Создание колонки
ALTER TABLE langchain_pg_embedding ADD COLUMN IF NOT EXISTS fts_vector tsvector;

-- 2. GIN индекс для быстрого поиска
CREATE INDEX IF NOT EXISTS idx_langchain_fts ON langchain_pg_embedding USING GIN (fts_vector);

-- 3. Функция для автоматического обновления
CREATE OR REPLACE FUNCTION update_fts_vector()
RETURNS TRIGGER AS $func$
BEGIN
    NEW.fts_vector := to_tsvector('russian', COALESCE(NEW.document, ''));
    RETURN NEW;
END;
$func$ LANGUAGE plpgsql;

-- 4. Триггер на вставку/обновление
CREATE TRIGGER trg_fts_update
BEFORE INSERT OR UPDATE ON langchain_pg_embedding
FOR EACH ROW
EXECUTE FUNCTION update_fts_vector();
```

### Как работает FTS

```
Документ с текстом: "Комплект поставки: чайник, подставка"
                           │
                           ▼
              to_tsvector('russian', text)
                           │
                           ▼
    'комплект':1 'поставк':2 'чайник':3 'подставк':4 'инструкц':5
    (стемминг: "чайник" → "чайник", "подставка" → "подставк")
```

При запросе `"чайник"`:
```
plainto_tsquery('russian', 'чайник') → 'чайник'
fts_vector @@ plainto_tsquery(...) → TRUE (совпадение)
```

---

## Этап 7: Гибридный поиск

### Алгоритм работы

```
backend/app/ingestion/pg_vector_store.py → hybrid_search()
```

```
Запрос пользователя: "Комплект поставки чайника"
                           │
            ┌────────────────┴────────────────┐
            ▼                                 ▼
    ┌───────────────┐                 ┌───────────────┐
    │ Vector Search │                 │  FTS (BM25)   │
    │ (PGVector)    │                 │               │
    └───────┬───────┘                 └───────┬───────┘
            │                                 │
            ▼                                 ▼
    Ранг 1: Vec=1                      Ранг 1: FTS=1
    Ранг 2: Vec=2                      Ранг 2: FTS=2
    Ранг 3: Vec=5                      ...
    ...                                Результаты не найдены: FTS=None
            │                                 │
            └────────────────┬────────────────┘
                               ▼
                    ┌─────────────────────┐
                    │  RRF (Fusion)       │
                    │  score = Σ 1/(60+r) │
                    └─────────────────────┘
                               │
                               ▼
                    Отсортированные результаты
                    (TOP_K=20)
```

### Формула RRF

```
RRF_score = 1/(60 + vector_rank) + 1/(60 + fts_rank)
```

| Ранг | 1/(60+rank) |
|------|-------------|
| 1 | 0.0164 |
| 2 | 0.0161 |
| 10 | 0.0143 |
| 50 | 0.0091 |

RRF даёт бонус документам, которые релевантны в **обоих** типах поиска.

### Пример из логов

```
[1] RRF=0.0325 | Vec=2 | FTS=1 | Src=400046761.pdf:0:24
```

- `Vec=2` — второй по семантике
- `FTS=1` — первый по точным словам
- `RRF=0.0325` — суммарный скор (0.0164 + 0.0161)

---

## Этап 8: Генерация ответа

### Промпт для LLM

```
backend/app/rag/get_answer.py → get_answer_on_question()
```

```python
PROMPT_TEMPLATE = """
Ты — ассистент, который отвечает на вопросы
ТОЛЬКО на основе предоставленного контекста...

Контекст:
{context}

Вопрос:
{question}

Правила:
- Отвечай ТОЛЬКО на основе контекста выше
- Если ответа в контексте нет — скажи "Я не нашёл ответа"
- Не выдумывай факты
- В конце ответа укажи источники
"""
```

### Формирование контекста

```python
context = "\n\n".join(
    f"[Источник: {doc.metadata.get('source_ref')}]\n{doc.page_content}"
    for doc in docs
)
```

Каждый найденный чанк добавляется как блок с указанием источника.

### Вызов Mistral AI

```python
from langchain_mistralai import ChatMistralAI

llm = ChatMistralAI(model="mistral-medium-2508", temperature=0)
response = llm.invoke(prompt)
```

| Параметр | Значение | Зачем |
|----------|---------|-------|
| `model` | mistral-medium-2508 | Качественная генерация |
| `temperature` | 0 | Воспроизводимые ответы (без "творчества") |

---

## Полный цикл: от вопроса до ответа

### 1. Пользователь пишет боту

```
"Комплект поставки чайника"
```

### 2. Бот отправляет запрос

```python
POST /ask/
{
    "question": "Комплект поставки чайника",
    "user_id": 1308644440,
    "username": "user"
}
```

### 3. Backend создаёт эмбеддинг вопроса

```python
embedding = embed_query("Комплект поставки чайника")
# [0.002, 0.066, -0.028, ...] (384 dimensions)
```

### 4. Гибридный поиск в PostgreSQL

```sql
-- Vector search
SELECT ... ORDER BY embedding <=> '[...]' LIMIT 40

-- FTS search
SELECT ... WHERE fts_vector @@ plainto_tsquery('russian', 'комплект поставки чайника')
ORDER BY ts_rank(...) DESC LIMIT 40

-- RRF fusion
SELECT * FROM combined ORDER BY (1/(60+vec_rank) + 1/(60+fts_rank)) DESC LIMIT 20
```

### 5. Формирование промпта

```
Контекст:
[Источник: 400046761.pdf:0:24]
ВНИМАНИЕ!
Данное изделие соответствует всем требуемым европейским и российским стандартам...
Чайник электрический - 1 шт. Подставка - 1 шт. Инструкция с гарантийным талоном - 1 шт.

Вопрос: Комплект поставки чайника
```

### 6. Mistral AI генерирует ответ

```
Комплект поставки электрического чайника BN-3016:
- Чайник электрический — 1 шт.
- Подставка — 1 шт.
- Инструкция с гарантийным талоном — 1 шт.

Источник: 400046761.pdf:0:24
```

### 7. Ответ пользователю

Бот отправляет сформированный текст в Telegram.

---

## Статусы документов

| Статус | Значение | Когда |
|--------|----------|-------|
| `⏳ Обрабатывается` | `indexing` | Документ загружен, идёт индексация |
| `✅ Готов` | `indexed` | Успешно проиндексирован |
| `❌ Ошибка` | `failed` | Ошибка при обработке |

При ошибке:
- Запись удаляется из БД
- Векторы удаляются из PGVector
- Файл удаляется с диска

---

## Обработка ошибок

### При загрузке документа

```python
try:
    ingest_document(path)
    await doc_repo.mark_indexed(db_doc)
except Exception as e:
    # 1. Удалить векторы
    delete_vectors_by_source(filename)
    # 2. Удалить файл
    os.remove(file_path)
    # 3. Удалить запись из БД
    await doc_repo.delete_document(db_doc)
```

### При удалении документа

```python
# 1. Удалить векторы из PGVector
delete_vectors_by_source(filename)

# 2. Удалить файл с диска
os.remove(storage_path)

# 3. Удалить запись из БД
await doc_repo.delete_document(document)
```

Все операции выполняются последовательно, ошибки не блокируют остальные.

## Аутентификация и роли

- **Автоматическая регистрация** — пользователи создаются при первом взаимодействии с ботом (`/start`)
- **Администраторы** — назначаются через `ADMIN_TG_IDS` в `.env` или командой `/add_admin @username`
- **Идентификация** — по Telegram user ID (без токенов/паролей)
- **Проверка прав** — `require_admin()` dependency на защищённых эндпоинтах

## Docker Compose сервисы

| Сервис | Образ | Порты | Зависимости |
|--------|-------|-------|-------------|
| `postgres` | `pgvector/pgvector:pg16` | 5432 | — |
| `backend` | Build из `./Dockerfile` | 8000 | postgres (healthy) |

> **Оптимизация:** Backend Dockerfile использует `--extra-index-url` для CPU-only PyTorch (экономия ~2 ГБ) и `BuildKit cache mount` для быстрых пересборок.
| `bot` | Build из `./Dockerfile.bot` | — | backend |

### Volumes

| Volume | Назначение |
|--------|------------|
| `pg_data` | Данные PostgreSQL |
| `storage_data` | Общие документы (backend ↔ bot) |
| `hf_cache` | Кэш моделей HuggingFace |

## Процесс разработки

### Первый запуск

При первом запуске администратор автоматически создаётся на основе `ADMIN_TG_IDS` из `.env`.

### Добавление нового админа

```bash
# Через бота
/add_admin @username
```

## Troubleshooting

### Ошибка подключения к бэкенду

Убедитесь, что бэкенд запущен:
```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

### Ошибка подключения к PostgreSQL

Проверьте расширение pgvector:
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### Бот не отвечает

1. Проверьте токен бота в `.env`
2. Проверьте `BACKEND_URL`
3. Убедитесь, что бэкенд запущен и доступен

### Ошибка при обработке документов

1. Проверьте логи бэкенда
2. Убедитесь, что формат файла поддерживается
3. Проверьте доступность модели эмбеддингов (первый запуск скачивает модель)

## Безопасность

> **Внимание:** В текущей версии `.env` и `docker-compose.yml` могут содержать реальные API ключи и токены. Перед публикацией репозитория:
> 1. Удалите все секреты из файлов
> 2. Добавьте `.env` в `.gitignore`
> 3. Используйте `.env.example` как шаблон
> 4. Ротируйте все暴露лённые ключи

## Мониторинг

Логи пишутся в stdout. Для продакшена рекомендуется настроить централизованное логирование.

## Лицензия

MIT License
