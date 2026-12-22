# Library Catalog

REST API для управления каталогом книг на FastAPI и PostgreSQL.

## Запуск через Docker Compose

Для запуска API и PostgreSQL скопируй шаблон настроек и собери сервисы:

```bash
cp -n .env.example .env
docker compose up --build -d
```

Compose ждёт готовности PostgreSQL. Затем контейнер API применяет миграции
и запускает Uvicorn. API доступен на порту 8000. При запуске в Compose
контейнер подключается к PostgreSQL по имени сервиса `postgres`.

Посмотреть логи можно командой `docker compose logs -f api`. Для остановки
сервисов используй `docker compose stop`.

## Локальный запуск через Poetry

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

## Доступ к операциям записи

Задайте секретный ключ в `WRITE_API_KEY` в локальном `.env` или в окружении
приложения. Для генерации ключа можно выполнить
`python -c 'import secrets; print(secrets.token_urlsafe(32))'`.

Передавайте ключ в заголовке `X-API-Key` при запросах POST, PUT, PATCH и DELETE.
В Swagger UI ключ можно ввести через **Authorize**. Если ключ не настроен
или передан неверно, операции записи возвращают `401`. GET-запросы к
каталогу и проверка состояния доступны без ключа.

Для POST каталога действует общий лимит в 10 запросов за 60 секунд после
проверки API-ключа. Лимит можно задать через `BOOK_CREATE_REQUESTS_PER_MINUTE`.
При превышении запрос получает `429`, а заголовок `Retry-After` содержит
число секунд до освобождения места в лимите. Счётчик хранится в памяти
процесса и сбрасывается при перезапуске. При нескольких воркерах у каждого
будет свой счётчик.
