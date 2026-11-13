from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from .base_repository import BaseRepository
from ...data.models.book import Book

class BookRepository(BaseRepository[Book]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, Book)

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
        """Поиск книг с фильтрацией."""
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
        """Подсчитать количество книг по фильтрам."""
        stmt = self._build_filter_query(
            title=title,
            author=author,
            genre=genre,
            year=year,
            available=available,
        )
        stmt = stmt.with_only_columns(func.count()).select_from(Book)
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
        """Собирает select-запрос с общими условиями фильтрации."""
        stmt = select(Book)
        conditions = []

        if title:
            # Регистронезависимый поиск по подстроке
            conditions.append(Book.title.ilike(f"%{title}%"))
        if author:
            conditions.append(Book.author.ilike(f"%{author}%"))
        if genre:
            conditions.append(Book.genre == genre)  # или ilike — на ваше усмотрение
        if year is not None:
            conditions.append(Book.year == year)
        if available is not None:
            conditions.append(Book.available == available)

        if conditions:
            stmt = stmt.where(*conditions)
        return stmt
