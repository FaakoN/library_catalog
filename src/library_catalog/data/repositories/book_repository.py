from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from .base_repository import BaseRepository
from ...data.models.book import Book


class BookRepository(BaseRepository[Book]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Book)

    async def delete(self, id: UUID) -> bool:
        stmt = delete(Book).where(Book.book_id == id).returning(Book.book_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def set_extra_if_matching(
        self,
        book_id: UUID,
        title: str,
        author: str,
        isbn: str | None,
        extra: dict,
    ) -> None:
        stmt = (
            update(Book)
            .where(
                Book.book_id == book_id,
                Book.title == title,
                Book.author == author,
                Book.isbn == isbn,
            )
            .values(extra=extra)
        )
        await self.session.execute(stmt)

    async def find_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Book]:
        """Поиск книг с фильтрацией и пагинацией."""
        stmt = self._build_filter_query(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )
        stmt = stmt.order_by(Book.book_id).limit(limit).offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_filters(
        self,
        title: str | None = None,
        author: str | None = None,
        genre: str | None = None,
        year: int | None = None,
        available: bool | None = None,
    ) -> int:
        """Подсчитать количество книг по фильтрам (без пагинации)."""
        conditions = self._build_conditions(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )
        stmt = select(func.count()).select_from(Book)
        if conditions:
            stmt = stmt.where(*conditions)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    def _build_filter_query(
        self,
        title: str | None,
        author: str | None,
        genre: str | None,
        year: int | None,
        available: bool | None,
    ):
        """Собирает select(Book) с общими условиями фильтрации."""
        conditions = self._build_conditions(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )
        stmt = select(Book)
        if conditions:
            stmt = stmt.where(*conditions)
        return stmt

    @staticmethod
    def _build_conditions(
        title: str | None,
        author: str | None,
        genre: str | None,
        year: int | None,
        available: bool | None,
    ) -> list:
        """Формирует список условий where для фильтров."""
        conditions = []

        if title:
            conditions.append(Book.title.ilike(f"%{title}%"))
        if author:
            conditions.append(Book.author.ilike(f"%{author}%"))
        if genre:
            conditions.append(Book.genre.ilike(f"%{genre}%"))
        if year is not None:
            conditions.append(Book.year == year)
        if available is not None:
            conditions.append(Book.available == available)

        return conditions
