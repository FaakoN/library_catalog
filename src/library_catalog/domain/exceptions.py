from uuid import UUID


class BookNotFound(Exception):
    def __init__(self, book_id: UUID) -> None:
        self.book_id = book_id
        super().__init__(f"Book with id {book_id} not found")


class BookISBNConflict(Exception):
    pass


class BookEnrichmentError(Exception):
    pass
