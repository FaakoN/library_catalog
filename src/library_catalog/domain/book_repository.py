from typing import Protocol
from uuid import UUID

from ..data.models.book import Book


class BookRepositoryProtocol(Protocol):
    async def create(self, obj: Book) -> Book: ...

    async def find_by_id(self, id: UUID) -> Book | None: ...

    async def update(self, obj: Book) -> Book: ...

    async def delete(self, id: UUID) -> bool: ...

    async def find_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Book]: ...

    async def count_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
    ) -> int: ...
