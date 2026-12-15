from uuid import UUID

from ...data.repositories.book_repository import BookRepository
from ...external.openlibrary.client import OpenLibraryClient
from ..exceptions import BookNotFound, OpenLibraryException
from ...data.models.book import Book

class BookService:
    def __init__(
        self,
        book_repository: BookRepository,
        openlibrary_client: OpenLibraryClient,
    ) -> None:
        self.book_repository = book_repository
        self.openlibrary_client = openlibrary_client

    async def create(self, book_data: Book) -> Book:
        book_data.extra = await self._enrich_book_data(book_data)

        book = await self.book_repository.create(
            obj=book_data,
        )
        return book

    async def find_by_id(self, book_id: UUID) -> Book:
        result = await self.book_repository.find_by_id(book_id)
        if not result:
            raise BookNotFound(book_id)
        return result

    async def update(self, book_id: UUID, book_data: Book) -> Book:
        book = await self.find_by_id(book_id)

        #Тут скорее всего узкое место - добавил поле надо что-то добавлять и тут, но по другому не могу придумать
        #Как вариант вот такая реализация
        #state = inspect(changes)
        #for column in state.mapper.column_attrs:
        #   attribute = state.attrs[column.key]
        #   if attribute.history.has_changes():
        #       setattr(book, column.key, attribute.value)
        #Но тут я переживаю, что окажутся в Book такие поля как book_id или extra,
        #Тут получается надо делать проверки?
        book.title = book_data.title
        book.author = book_data.author
        book.year = book_data.year
        book.genre = book_data.genre
        book.pages = book_data.pages
        book.isbn = book_data.isbn
        book.description = book_data.description

        updated = await self.book_repository.update(
            book
        )
        return updated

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

    async def _enrich_book_data(
        self,
        book_data: Book,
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
