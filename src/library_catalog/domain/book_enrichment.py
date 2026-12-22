from typing import Protocol

class BookEnrichment(Protocol):
    async def enrich(self,
                title: str,
                author: str,
                isbn: str | None,
                ) -> dict | None: ...