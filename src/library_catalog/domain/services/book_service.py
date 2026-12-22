from contextlib import asynccontextmanager
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ...data.models.book import Book
from ..book_repository import BookRepositoryProtocol
from ..exceptions import BookISBNConflict, BookNotFound


class BookService:
    def __init__(
        self,
        book_repository: BookRepositoryProtocol,
        session: AsyncSession,
    ) -> None:
        self.book_repository = book_repository
        self.session = session

    async def create(self, book_data: Book) -> Book:
        async with self._isbn_write_transaction():
            book = await self.book_repository.create(obj=book_data)
        return book

    async def find_by_id(self, book_id: UUID) -> Book:
        result = await self.book_repository.find_by_id(book_id)
        if not result:
            raise BookNotFound(book_id)
        return result

    async def update(self, book_id: UUID, book_data: Book) -> Book:
        async with self._isbn_write_transaction():
            book = await self.find_by_id(book_id)
            book.title = book_data.title
            book.author = book_data.author
            book.year = book_data.year
            book.genre = book_data.genre
            book.pages = book_data.pages
            book.isbn = book_data.isbn
            book.description = book_data.description

            updated = await self.book_repository.update(book)

        return updated

    async def update_availability(self, book_id: UUID, available: bool) -> Book:
        async with self.session.begin():
            book = await self.find_by_id(book_id)
            book.available = available
            return await self.book_repository.update(book)

    @asynccontextmanager
    async def _isbn_write_transaction(self):
        try:
            async with self.session.begin():
                yield
        except IntegrityError as exc:
            if getattr(exc.driver_exception, "constraint_name", None) == "uq_books_isbn":
                raise BookISBNConflict("A book with this ISBN already exists") from exc
            raise

    async def delete(self, book_id: UUID) -> None:
        async with self.session.begin():
            result = await self.book_repository.delete(id=book_id)
            if not result:
                raise BookNotFound(book_id)

    async def find_by_filter(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Book]:
        result = await self.book_repository.find_by_filters(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
            limit=limit,
            offset=offset,
        )
        return result

    async def count_by_filter(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
    ) -> int:
        return await self.book_repository.count_by_filters(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )
