from pydantic import BaseModel, Field


class OpenLibrarySearchDoc(BaseModel):
    title: str | None = None
    author_name: list[str] | None = Field(None, alias="author_name")
    cover_i: int | None = Field(None, alias="cover_i")
    subject: list[str] | None = None
    publisher: list[str] | None = None
    language: list[str] | None = None
    ratings_average: float | None = Field(None, alias="ratings_average")

    model_config = {
        "populate_by_name": True,
        "extra": "ignore",
    }


class OpenLibrarySearchResponse(BaseModel):
    num_found: int = Field(..., alias="numFound")
    docs: list[OpenLibrarySearchDoc]

    model_config = {
        "populate_by_name": True,
        "extra": "ignore",
    }
