from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status

from ...book_enrichment_task import enrich_created_book
from ...dependencies import BookServiceDep, get_openlibrary_client
from ...rate_limit import limit_book_creation
from ...security import require_write_key
from ..schemas.book import CreateBook, ShowBook, UpdateBookAvailability
from ..schemas.common import PaginatedResponse, PaginationParams
from ....data.models.book import Book

router = APIRouter(prefix="/books", tags=["Books"])


@router.post(
    "/",
    dependencies=[Depends(limit_book_creation)],
    responses={
        409: {"description": "Книга с таким ISBN уже существует"},
        429: {"description": "Превышен лимит создания книг"},
    },
    response_model=ShowBook,
    status_code=status.HTTP_201_CREATED,
    summary="Создать книгу",
    description="Создать новую книгу в каталоге",
)
async def create_book(
    book_data: CreateBook,
    service: BookServiceDep,
    background_tasks: BackgroundTasks,
) -> ShowBook:
    book = await service.create(Book(**book_data.model_dump()))
    response = ShowBook.model_validate(book)
    background_tasks.add_task(
        enrich_created_book,
        response.book_id,
        response.title,
        response.author,
        response.isbn,
        get_openlibrary_client(),
    )
    return response


@router.get(
    "/",
    response_model=PaginatedResponse[ShowBook],
    summary="Получить список книг",
    description="Получить список книг с фильтрацией и пагинацией",
)
async def get_books(
    service: BookServiceDep,
    pagination: Annotated[PaginationParams, Depends()],
    title: str | None = Query(None, description="Поиск по названию"),
    author: str | None = Query(None, description="Поиск по автору"),
    genre: str | None = Query(None, description="Фильтр по жанру"),
    year: int | None = Query(None, description="Фильтр по году"),
    available: bool | None = Query(None, description="Фильтр по доступности"),
) -> PaginatedResponse[ShowBook]:
    books = await service.find_by_filter(
        title=title,
        author=author,
        genre=genre,
        year=year,
        available=available,
        limit=pagination.limit,
        offset=pagination.offset,
    )

    total = await service.count_by_filter(
        title=title,
        author=author,
        genre=genre,
        year=year,
        available=available,
    )

    return PaginatedResponse.create(books, total, pagination)


@router.get(
    "/{book_id}",
    response_model=ShowBook,
    summary="Получить книгу",
    description="Получить информацию о книге по ID",
)
async def get_book(
    book_id: UUID,
    service: BookServiceDep,
) -> ShowBook:
    book = await service.find_by_id(book_id)
    return ShowBook.model_validate(book)


@router.put(
    "/{book_id}",
    dependencies=[Depends(require_write_key)],
    responses={409: {"description": "Книга с таким ISBN уже существует"}},
    response_model=ShowBook,
    summary="Обновить книгу",
    description="Полное обновление книги (передаются все поля)",
)
async def update_book(
    book_id: UUID,
    book_data: CreateBook,
    service: BookServiceDep,
) -> ShowBook:
    book = await service.update(book_id, Book(**book_data.model_dump()))
    return ShowBook.model_validate(book)


@router.patch(
    "/{book_id}",
    dependencies=[Depends(require_write_key)],
    response_model=ShowBook,
    summary="Изменить доступность книги",
)
async def update_book_availability(
    book_id: UUID,
    book_data: UpdateBookAvailability,
    service: BookServiceDep,
) -> ShowBook:
    book = await service.update_availability(book_id, book_data.available)
    return ShowBook.model_validate(book)


@router.delete(
    "/{book_id}",
    dependencies=[Depends(require_write_key)],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить книгу",
    description="Удалить книгу из каталога",
)
async def delete_book(
    book_id: UUID,
    service: BookServiceDep,
) -> None:
    await service.delete(book_id)
