import logging
from uuid import UUID

from ..core.database import async_session_maker
from ..data.repositories.book_repository import BookRepository
from ..domain.book_enrichment import BookEnrichment
from ..domain.exceptions import BookEnrichmentError

logger = logging.getLogger(__name__)


async def enrich_created_book(
    book_id: UUID,
    title: str,
    author: str,
    isbn: str | None,
    enricher: BookEnrichment,
) -> None:
    try:
        extra = await enricher.enrich(title=title, author=author, isbn=isbn)
        if extra:
            async with async_session_maker.begin() as session:
                await BookRepository(session).set_extra_if_matching(
                    book_id, title, author, isbn, extra
                )
    except BookEnrichmentError as exc:
        logger.warning("Could not enrich book %s: %s", book_id, exc)
    except Exception:
        logger.exception("Background enrichment failed for book %s", book_id)
