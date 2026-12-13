from uuid import UUID

from ..core.exceptions import AppException, NotFoundException


class BookNotFound(NotFoundException):
    def __init__(self, book_id: UUID) -> None:
        super().__init__(resource="Book", identifier=book_id)


class OpenLibraryException(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(
            message=f"Open Library API error: {message}",
            status_code=503,
        )


class OpenLibraryTimeoutException(OpenLibraryException):
    def __init__(self, timeout: float) -> None:
        super().__init__(
            message=f"Open Library API timeout after {timeout}s",
        )
        self.status_code = 504
