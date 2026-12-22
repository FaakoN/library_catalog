FROM python:3.14-slim AS build

WORKDIR /app
ENV VIRTUAL_ENV=/opt/venv

RUN pip install --no-cache-dir poetry==2.5.1 \
    && python -m venv "$VIRTUAL_ENV"

ENV PATH="/opt/venv/bin:$PATH"
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root --no-interaction

FROM python:3.14-slim

ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

RUN groupadd --system catalog && useradd --system --gid catalog catalog
COPY --from=build /opt/venv /opt/venv
COPY src ./src
COPY alembic ./alembic
COPY alembic.ini ./
RUN chmod -R a+rX src alembic alembic.ini

USER catalog
EXPOSE 8000
CMD ["uvicorn", "src.library_catalog.main:app", "--host", "0.0.0.0", "--port", "8000"]
