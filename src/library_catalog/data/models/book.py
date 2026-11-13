from ...core.database import Base
import uuid
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import String, Integer, Boolean

class Book(Base):
    __tablename__ = "books"

    book_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    title: Mapped[str] = mapped_column(
        String(500),
        index=True,
    )

    author: Mapped[str] = mapped_column(
        String(300),
        index=True,
    )

    year: Mapped[int] = mapped_column(
        Integer,
        index=True,
    )

    genre: Mapped[str] = mapped_column(
        String(100),
    )

    pages: Mapped[int] = mapped_column(
        Integer,
    )

    available: Mapped[bool] = mapped_column(
        Boolean,
        index=True,
    )

    def __repr__(self):
         return f"<Book(id={self.book_id}, title='{self.title}')>"
