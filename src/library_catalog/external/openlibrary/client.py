from json import JSONDecodeError

import httpx
from pydantic import ValidationError

from ..base.base_client import BaseApiClient
from .exceptions import OpenLibraryException, OpenLibraryTimeoutException
from .schemas import OpenLibrarySearchDoc, OpenLibrarySearchResponse


class OpenLibraryClient(BaseApiClient):
    def __init__(
        self,
        base_url: str = "https://openlibrary.org",
        timeout: float = 10.0,
    ) -> None:
        super().__init__(base_url=base_url, timeout=timeout)

    def client_name(self) -> str:
        return "openlibrary"

    async def search_by_isbn(self, isbn: str) -> dict:
        return await self._search({"isbn": isbn, "limit": 1})

    async def search_by_title_author(
        self,
        title: str,
        author: str,
    ) -> dict:
        return await self._search({"title": title, "author": author, "limit": 1})

    async def _search(self, params: dict[str, str | int]) -> dict:
        try:
            data = await self._get("/search.json", params=params)
            response = OpenLibrarySearchResponse.model_validate(data)
        except httpx.TimeoutException as exc:
            raise OpenLibraryTimeoutException(self.timeout) from exc
        except httpx.HTTPError as exc:
            raise OpenLibraryException(str(exc)) from exc
        except (JSONDecodeError, ValidationError) as exc:
            raise OpenLibraryException("Invalid search response") from exc

        if not response.docs:
            return {}

        return self._extract_book_data(response.docs[0])

    async def enrich(
        self,
        title: str,
        author: str,
        isbn: str | None = None,
    ) -> dict | None:
        if isbn:
            data = await self.search_by_isbn(isbn)
            if data:
                return data

        return await self.search_by_title_author(title, author)

    def _extract_book_data(self, doc: OpenLibrarySearchDoc) -> dict:
        result: dict = {}

        if cover_id := doc.cover_i:
            result["cover_url"] = (
                f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
            )

        if subjects := doc.subject:
            result["subjects"] = subjects[:10]

        if publisher := doc.publisher:
            result["publisher"] = publisher[0]

        if language := doc.language:
            result["language"] = language[0]

        if ratings := doc.ratings_average:
            result["rating"] = ratings

        return result
