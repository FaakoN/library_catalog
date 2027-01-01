from math import ceil
from time import monotonic

from fastapi import Depends, HTTPException, Request, status

from ..core.config import settings
from .security import require_write_key

BOOK_CREATE_WINDOW_SECONDS = 60


async def limit_book_creation(
    request: Request,
    _authorized: None = Depends(require_write_key),
) -> None:
    timestamps = request.app.state.book_create_timestamps
    now = monotonic()
    cutoff = now - BOOK_CREATE_WINDOW_SECONDS

    while timestamps and timestamps[0] <= cutoff:
        timestamps.popleft()

    if len(timestamps) >= settings.book_create_requests_per_minute:
        retry_after = ceil(timestamps[0] + BOOK_CREATE_WINDOW_SECONDS - now)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Book creation rate limit exceeded",
            headers={"Retry-After": str(retry_after)},
        )

    timestamps.append(now)
