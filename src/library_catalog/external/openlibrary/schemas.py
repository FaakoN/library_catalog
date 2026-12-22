from pydantic import AliasChoices, BaseModel, Field


class OpenLibrarySearchDoc(BaseModel):
    title: str | None = None
    author_name: list[str] | None = None
    cover_i: int | None = None
    subject: list[str] | None = None
    publisher: list[str] | None = None
    language: list[str] | None = None
    ratings_average: float | None = None


class OpenLibrarySearchResponse(BaseModel):
    num_found: int | None = Field(
        default=None, validation_alias=AliasChoices("numFound", "num_found")
    )
    docs: list[OpenLibrarySearchDoc]
