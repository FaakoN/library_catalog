from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from src.library_catalog.api import rate_limit
from src.library_catalog.api.dependencies import get_book_service
from src.library_catalog.api.v1.routers import books
from src.library_catalog.core.config import settings
from src.library_catalog.domain.exceptions import BookISBNConflict, BookNotFound
from src.library_catalog.main import app

BOOK_DATA = {"title": "Book", "author": "Author", "year": 2020, "genre": "Test", "pages": 1}
HEADERS = {"X-API-Key": "test-key"}


@pytest.fixture
def catalog(monkeypatch):
    book_id = uuid4()
    now = datetime.now(timezone.utc)
    book = SimpleNamespace(
        **BOOK_DATA, book_id=book_id, isbn=None, description=None, available=True,
        extra=None, created_at=now, updated_at=now,
    )
    service = SimpleNamespace(
        create=AsyncMock(return_value=book),
        update=AsyncMock(),
        update_availability=AsyncMock(),
        delete=AsyncMock(),
        find_by_filter=AsyncMock(return_value=[]),
        count_by_filter=AsyncMock(return_value=0),
    )
    monkeypatch.setattr(settings, "write_api_key", SecretStr(HEADERS["X-API-Key"]))
    monkeypatch.setattr(settings, "book_create_requests_per_minute", 2)
    monkeypatch.setitem(app.dependency_overrides, get_book_service, lambda: service)
    monkeypatch.setattr(books, "enrich_created_book", AsyncMock())
    monkeypatch.setattr(books, "get_openlibrary_client", lambda: object())
    app.state.book_create_timestamps.clear()
    url = f"{settings.api_v1_prefix}/books/"
    yield TestClient(app), url, book, service
    app.state.book_create_timestamps.clear()


def test_reads_are_public_and_writes_require_key(catalog):
    client, url, book, service = catalog
    assert client.get(url).status_code == 200
    assert client.post(url).status_code == 401
    for method in ("PUT", "PATCH", "DELETE"):
        assert client.request(method, f"{url}{book.book_id}").status_code == 401
    assert client.post(url, json=BOOK_DATA, headers={"X-API-Key": "wrong"}).status_code == 401
    service.create.assert_not_awaited()


def test_create_limit_expires_and_only_counts_authorized_posts(catalog, monkeypatch):
    client, url, book, service = catalog
    now = 100
    monkeypatch.setattr(rate_limit, "monotonic", lambda: now)
    assert client.post(url, json=BOOK_DATA).status_code == 401
    for _ in range(2):
        assert client.post(url, json=BOOK_DATA, headers=HEADERS).status_code == 201
    now = 110
    denied = client.post(url, json=BOOK_DATA, headers=HEADERS)
    assert denied.status_code == 429
    assert denied.headers["Retry-After"] == "50"
    assert service.create.await_count == books.enrich_created_book.await_count == 2
    assert client.get(url).status_code == 200
    assert client.delete(f"{url}{book.book_id}", headers=HEADERS).status_code == 204
    now = 160
    assert client.post(url, json=BOOK_DATA, headers=HEADERS).status_code == 201


def test_duplicate_isbn_returns_conflict_on_create_and_update(catalog):
    client, url, book, service = catalog
    service.create.side_effect = BookISBNConflict("Duplicate ISBN")
    service.update.side_effect = BookISBNConflict("Duplicate ISBN")
    payload = {**BOOK_DATA, "isbn": "978-0-13-468599-1"}
    assert client.post(url, json=payload, headers=HEADERS).status_code == 409
    assert service.create.call_args.args[0].isbn == "9780134685991"
    assert client.put(f"{url}{book.book_id}", json=payload, headers=HEADERS).status_code == 409
    books.enrich_created_book.assert_not_awaited()


def test_unknown_fields_are_rejected(catalog):
    client, url, book, service = catalog
    item = f"{url}{book.book_id}"
    invalid_book = {**BOOK_DATA, "typo": 1}
    assert client.post(url, json=invalid_book, headers=HEADERS).status_code == 422
    assert client.put(item, json=invalid_book, headers=HEADERS).status_code == 422
    assert client.patch(item, json={"available": False, "title": "New"}, headers=HEADERS).status_code == 422
    service.create.assert_not_awaited()
    service.update.assert_not_awaited()
    service.update_availability.assert_not_awaited()


def test_patch_availability(catalog):
    client, url, book, service = catalog
    item = f"{url}{book.book_id}"
    book.available = False
    service.update_availability.return_value = book
    response = client.patch(item, json={"available": False}, headers=HEADERS)
    assert response.status_code == 200
    assert response.json()["available"] is False
    assert response.json()["title"] == BOOK_DATA["title"]
    service.update_availability.assert_awaited_once_with(book.book_id, False)

    service.update_availability.side_effect = BookNotFound(book.book_id)
    assert client.patch(item, json={"available": True}, headers=HEADERS).status_code == 404
