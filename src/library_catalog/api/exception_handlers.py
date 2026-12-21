from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from ..domain.exceptions import BookNotFound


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