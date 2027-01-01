from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="Номер страницы (начиная с 1)")
    page_size: int = Field(
        20,
        ge=1,
        le=100,
        description="Количество элементов на странице",
    )

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T] = Field(..., description="Элементы текущей страницы")
    total: int = Field(..., ge=0, description="Общее количество элементов")
    page: int = Field(..., ge=1, description="Текущая страница")
    page_size: int = Field(..., ge=1, description="Размер страницы")
    pages: int = Field(..., ge=0, description="Общее количество страниц")

    @classmethod
    def create(
        cls,
        items: list[T],
        total: int,
        pagination: PaginationParams,
    ) -> "PaginatedResponse[T]":
        pages = (total + pagination.page_size - 1) // pagination.page_size
        return cls(
            items=items,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            pages=pages,
        )


class HealthCheckResponse(BaseModel):
    status: str = Field("healthy", description="Состояние сервиса")
    database: str = Field("connected", description="Состояние подключения к БД")
