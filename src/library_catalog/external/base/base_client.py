from abc import ABC, abstractmethod
from typing import Any

import httpx


class BaseApiClient(ABC):
    def __init__(
        self,
        base_url: str,
        timeout: float = 10.0,
        retries: int = 3,
        backoff: float = 0.5,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff
        self._client = httpx.AsyncClient(timeout=self.timeout)

    @abstractmethod
    def client_name(self) -> str:
        pass

    def _build_url(self, path: str) -> str:
        if not path.startswith("/"):
            path = "/" + path
        return self.base_url + path

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        url = self._build_url(path)

        for attempt in range(self.retries):
            try:
                response = await self._client.request(
                    method=method,
                    url=url,
                    params=params,
                    json=json,
                    headers=headers,
                )
                response.raise_for_status()
                return response.json()

            except httpx.TimeoutException:
                if attempt == self.retries - 1:
                    raise
                import asyncio

                wait_time = self.backoff * (2 ** attempt)
                await asyncio.sleep(wait_time)

            except httpx.HTTPStatusError as exc:
                if exc.response.status_code >= 500 and attempt < self.retries - 1:
                    import asyncio

                    wait_time = self.backoff * (2 ** attempt)
                    await asyncio.sleep(wait_time)
                else:
                    raise

    async def _get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        return await self._request("GET", path, params=params, headers=headers)

    async def close(self) -> None:
        await self._client.aclose()
