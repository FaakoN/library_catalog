from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, field_validator
from datetime import date

class CreateBook(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    author: str = Field(min_length=1, max_length=300)
    year: int = Field(ge=0)
    genre: str = Field(min_length=1, max_length=100)
    pages: int = Field(gt=0)
    available: bool = True

    @field_validator("year")
    @classmethod
    def year_not_in_future(cls, v: int) -> int:
        current = date.today().year
        if v > current:
            raise ValueError(f"year not be {current}")
        return v

class ShowBook(CreateBook):
    model_config = ConfigDict(from_attributes=True)
    book_id: UUID
    year: int = Field(ge=0)
