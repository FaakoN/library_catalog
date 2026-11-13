# src/library_catalog/core/exceptions.py
"""Базовые исключения приложения."""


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