from uuid import UUID

from ...api.v1.schemas.book import CreateBook, ShowBook
from ...data.repositories.book_repository import BookRepository
from ...external.openlibrary.client import OpenLibraryClient
from ..exceptions import BookNotFound, OpenLibraryException
from ..mappers.book_mapper import BookMapper


class BookService:
    def __init__(
        self,
        book_repository: BookRepository,
        openlibrary_client: OpenLibraryClient,
    ) -> None:
        self.book_repository = book_repository
        self.openlibrary_client = openlibrary_client

    async def create(self, book_data: CreateBook) -> ShowBook:
        extra = await self._enrich_book_data(book_data)

        book = await self.book_repository.create(
            title=book_data.title,
            author=book_data.author,
            year=book_data.year,
            genre=book_data.genre,
            pages=book_data.pages,
            isbn=book_data.isbn,
            description=book_data.description,
            extra=extra,
        )
        return BookMapper.to_show_book(book)

    async def find_by_id(self, book_id: UUID) -> ShowBook:
        result = await self.book_repository.find_by_id(book_id)
        if not result:
            raise BookNotFound(book_id)
        return BookMapper.to_show_book(result)

    async def find_all(
        self,
        limit: int = 100,
        offset: int = 0,
    ) -> list[ShowBook]:
        result = await self.book_repository.find_all(offset=offset, limit=limit)
        return BookMapper.to_show_books(result)

    async def update(self, book_id: UUID, book_data: CreateBook) -> ShowBook:
        updated = await self.book_repository.update(
            book_id,
            **book_data.model_dump(),
        )
        if updated is None:
            raise BookNotFound(book_id)
        return BookMapper.to_show_book(updated)

    async def delete(self, book_id: UUID) -> None:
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
    ) -> list[ShowBook]:
        result = await self.book_repository.find_by_filters(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
            limit=limit,
            offset=offset,
        )
        return BookMapper.to_show_books(result)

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

    async def _enrich_book_data(
        self,
        book_data: CreateBook,
    ) -> dict | None:
        try:
            extra = await self.openlibrary_client.enrich(
                title=book_data.title,
                author=book_data.author,
                isbn=book_data.isbn,
            )
            return extra if extra else None
        except OpenLibraryException:
            import logging

            logger = logging.getLogger(__name__)
            logger.warning(
                "Failed to enrich book data from Open Library",
                extra={"title": book_data.title, "author": book_data.author},
            )
            return None
