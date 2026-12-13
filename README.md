# Library Catalog

REST API для управления каталогом книг на FastAPI и PostgreSQL.

## Локальный запуск

Понадобятся Python 3.14, Poetry 2.x и запущенный Docker с командой `docker compose`. Все команды выполняй из корня репозитория.

1. Установи зависимости из `poetry.lock`:

   ```bash
   poetry env use python3.14
   poetry install --no-root
   ```

2. Создай локальный файл конфигурации, если его ещё нет:

   ```bash
   cp -n .env.example .env
   ```

   Адрес `DATABASE_URL` в примере соответствует PostgreSQL из `docker-compose.yaml`. Для подключения к своей базе укажи её адрес в `.env`.

3. Запусти PostgreSQL и проверь его готовность:

   ```bash
   docker compose up -d postgres
   docker compose exec postgres pg_isready -U postgres -d library_catalog
   ```

   Когда `pg_isready` выведет `accepting connections`, примени миграции:

   ```bash
   poetry run alembic upgrade head
   ```

4. Запусти API:

   ```bash
   poetry run uvicorn src.library_catalog.main:app --reload
   ```

## Проверка запуска

- [Swagger UI](http://127.0.0.1:8000/docs)
- [ReDoc](http://127.0.0.1:8000/redoc)
- [Проверка подключения к PostgreSQL](http://127.0.0.1:8000/api/v1/health/) — в ответе должно быть `"database": "connected"`.

Чтобы остановить API, нажми **Ctrl+C**. Чтобы остановить PostgreSQL, выполни `docker compose stop postgres`.

