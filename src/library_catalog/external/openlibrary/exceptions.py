from ...domain.exceptions import BookEnrichmentError

class OpenLibraryException(BookEnrichmentError):
    def __init__(self, message: str) -> None:
        super().__init__(
            f"Open Library API error: {message}",
        )


class OpenLibraryTimeoutException(OpenLibraryException):
    def __init__(self, timeout: float) -> None:
        super().__init__(
            message=f"Open Library API timeout after {timeout}s",
        )
