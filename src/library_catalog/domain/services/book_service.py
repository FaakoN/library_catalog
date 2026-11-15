from library_catalog.data.repositories.book_repository import BookRepository
from ..exceptions import BookNotFound
from ...data.models.pydantic_books import ShowBook, CreateBook
from uuid import UUID

class BookService:
    def __init__(self, book_repository: BookRepository):
        self.book_repository = book_repository

    async def create(self, book_data: CreateBook) -> ShowBook:
        book = await self.book_repository.create(title=book_data.title,
                    author=book_data.author,
                    year=book_data.year,
                    genre=book_data.genre,
                    pages=book_data.pages,
                    available=book_data.available,
                    )
        return ShowBook.model_validate(book)

    async def find_by_id(self, book_id: UUID) -> ShowBook:
        result = await self.book_repository.find_by_id(book_id)
        if not result:
            raise BookNotFound(book_id)
        return ShowBook.model_validate(result)

    async def find_all(self,
                       limit: int = 100,
                       offset: int = 0,
                       ) -> list[ShowBook]:
        result = await self.book_repository.find_all(offset=offset, limit=limit)
        return list(map(ShowBook.model_validate, result))

    async def update(self, book_id: UUID, book_data: CreateBook) -> ShowBook:
        updated = await self.book_repository.update(
            book_id,
            **book_data.model_dump(),
        )
        if updated is None:
            raise BookNotFound(book_id)
        return ShowBook.model_validate(updated)

    async def delete(self, book_id: UUID) -> None:
        result = await self.book_repository.delete(id=book_id)
        if not result:
            raise BookNotFound(book_id)


    async def find_by_filter(self,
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
        result = list(map(ShowBook.model_validate, result))
        return result

    async def count_by_filter(self,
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