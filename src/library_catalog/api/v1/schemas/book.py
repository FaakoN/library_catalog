import re
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    author: str = Field(..., min_length=1, max_length=300)
    year: int = Field(..., ge=1000, le=2100)
    genre: str = Field(..., min_length=1, max_length=100)
    pages: int = Field(..., gt=0)


class CreateBook(BookBase):
    model_config = ConfigDict(extra="forbid")

    isbn: str | None = None
    description: str | None = Field(None, max_length=5000)

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, v: str | None) -> str | None:
        if v is None:
            return v

        clean = v.replace("-", "").replace(" ", "").upper()

        if re.fullmatch(r"[0-9]{9}[0-9X]", clean):
            digits = [int(digit) for digit in clean[:9]]
            digits.append(10 if clean[-1] == "X" else int(clean[-1]))
            checksum = sum(
                digit * weight for digit, weight in zip(digits, range(10, 0, -1))
            )
            if checksum % 11 != 0:
                raise ValueError("Invalid ISBN-10 checksum")
        elif re.fullmatch(r"[0-9]{13}", clean):
            checksum = sum(
                int(digit) * (1 if index % 2 == 0 else 3)
                for index, digit in enumerate(clean)
            )
            if checksum % 10 != 0:
                raise ValueError("Invalid ISBN-13 checksum")
        else:
            raise ValueError(
                "ISBN must be 10 or 13 digits, with X allowed at the end of ISBN-10"
            )

        return clean


class UpdateBookAvailability(BaseModel):
    model_config = ConfigDict(extra="forbid")

    available: bool


class ShowBook(BookBase):
    book_id: UUID
    available: bool
    isbn: str | None
    description: str | None
    extra: dict | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
