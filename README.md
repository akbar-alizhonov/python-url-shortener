# URL Shortener (Python 3.12+, FastAPI, sqlite3 stdlib)

Минималистичный сервис сокращения ссылок.

## Функциональность

- `POST /shorten` — создать короткую ссылку
- `GET /{code}` — редирект на оригинальный URL
- **Бонус**:
  - `PUT /{code}` — обновить длинный URL по коду
  - `DELETE /{code}` — удалить ссылку

Хранение: `sqlite3` (без ORM).  
Тесты: `pytest` + `httpx`.

## Быстрый старт

### 1) Установить зависимости

Рекомендуется виртуальное окружение:

```bash
poetry install
```

### 2) Запустить приложение

По умолчанию БД создаётся в файле `./data/app.db`.
Если нужно настроить то создаем файл .env
```bash
cp .env.example .env
```

Открыть Swagger UI: `http://127.0.0.1:8000/docs`

### 3) Пример запросов

Создать короткую ссылку:

```bash
curl -X POST http://127.0.0.1:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com/some/very/long/path?utm=1"}'
```

Создать с кастомным кодом:

```bash
curl -X POST http://127.0.0.1:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com","custom_code":"ex"}'
```

Редирект:

```bash
curl -i http://127.0.0.1:8000/ex
```

### 4) Запуск тестов

```bash
poetry run pytest
```

## Переменные окружения

- `DATABASE_PATH` — путь к sqlite файлу (по умолчанию `./data/app.db`)
- `CODE_LENGTH` — длина генерируемого кода (по умолчанию `7`)


## Наброски на будущее

- миграции (например, отдельные SQL-скрипты + контроль версии схемы)
- rate limiting, защита от брутфорса, анти-абьюз
- нормализация URL (например, удалять трекинг-параметры по правилам), валидация
- TTL/expiration, архивирование
- отдельный домен/хост под short links
- метрики (Prometheus), трассировка, structured logging
- idempotency для создания ссылок (например, уникальный ключ на `(normalized_url)`)
- управление пользователями/ключами API
