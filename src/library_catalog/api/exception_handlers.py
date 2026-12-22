from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ..domain.exceptions import BookISBNConflict, BookNotFound


def register_book_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BookNotFound)
    async def handle_book_not_found(
        request: Request,
        exc: BookNotFound,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @app.exception_handler(BookISBNConflict)
    async def handle_isbn_conflict(
        request: Request,
        exc: BookISBNConflict,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": str(exc)},
        )
