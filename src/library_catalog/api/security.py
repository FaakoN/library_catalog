from secrets import compare_digest
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader

from ..core.config import settings

write_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def require_write_key(
    api_key: Annotated[str | None, Depends(write_api_key_header)],
) -> None:
    configured_key = settings.write_api_key
    expected = configured_key.get_secret_value() if configured_key else ""
    if not expected or not api_key or not compare_digest(
        api_key.encode("utf-8"), expected.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
            headers={"WWW-Authenticate": "APIKey"},
        )
