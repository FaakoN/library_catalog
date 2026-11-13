from uuid import UUID

from ..core.exceptions import AppException, NotFoundException

class BookNotFound(NotFoundException):
    def __init__(self, book_id: UUID) -> None:
        super().__init__(resource="Book", identifier=book_id)
