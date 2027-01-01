import os

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from src.library_catalog.api.v1.schemas.book import CreateBook
from src.library_catalog.core.config import settings
from src.library_catalog.data.models.book import Book
from src.library_catalog.data.repositories.book_repository import BookRepository
from src.library_catalog.domain.exceptions import BookISBNConflict
from src.library_catalog.domain.services.book_service import BookService

pytestmark = pytest.mark.skipif(
    os.getenv("RUN_POSTGRES_TESTS") != "1",
    reason="Set RUN_POSTGRES_TESTS=1 to run against migrated PostgreSQL",
)


@pytest.mark.asyncio
async def test_duplicate_isbn_rolls_back_create_and_update():
    engine = create_async_engine(str(settings.database_url), poolclass=NullPool)
    try:
        async with engine.connect() as conn:
            await conn.execute(text("""
                CREATE TEMP TABLE books (
                    LIKE books INCLUDING DEFAULTS,
                    CONSTRAINT uq_books_isbn UNIQUE (isbn)
                )
            """))
            await conn.commit()
            async with AsyncSession(conn, expire_on_commit=False) as session:
                service = BookService(BookRepository(session), session)
                values = dict(title="Book", author="Author", year=2020, genre="Test", pages=1)
                formatted = CreateBook(**values, isbn="978-0-13-468599-1")
                canonical = CreateBook(**values, isbn="9780134685991")
                await service.create(Book(**formatted.model_dump()))

                with pytest.raises(BookISBNConflict):
                    await service.create(Book(**canonical.model_dump()))

                other = await service.create(Book(**values))
                other_id = other.book_id
                with pytest.raises(BookISBNConflict):
                    await service.update(other_id, Book(**canonical.model_dump()))

                assert await session.scalar(select(func.count()).select_from(Book)) == 2
                assert (await service.find_by_id(other_id)).isbn is None
    finally:
        await engine.dispose()
