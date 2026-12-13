# src/library_catalog/core/exceptions.py
"""Базовые исключения приложения."""

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Базовое исключение приложения.

    Атрибуты:
        message: текст ошибки для клиента
        status_code: HTTP статус-код ответа
    """

    def __init__(self, message: str = "Application error", status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundException(AppException):
    """Ресурс не найден (HTTP 404).

    Может принимать либо готовое сообщение,
    либо resource + identifier для автоформирования текста.
    """

    def __init__(
            self,
            message: str | None = None,
            resource: str | None = None,
            identifier: object | None = None,
    ):
        if message is None:
            if resource is not None and identifier is not None:
                message = f"{resource} with id '{identifier}' not found"
            elif resource is not None:
                message = f"{resource} not found"
            else:
                message = "Resource not found"

        super().__init__(message=message, status_code=404)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.message},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": jsonable_encoder(exc.errors())},
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"},
        )