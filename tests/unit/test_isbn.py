import pytest
from pydantic import ValidationError

from src.library_catalog.api.v1.schemas.book import CreateBook


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, None),
        ("978-0-13-468599-1", "9780134685991"),
        ("0 306 40615 2", "0306406152"),
        ("0-8044-2957-x", "080442957X"),
    ],
)
def test_normalizes_valid_isbn(raw, expected):
    book = CreateBook(title="Book", author="Author", year=2020, genre="Test", pages=1, isbn=raw)
    assert book.isbn == expected


@pytest.mark.parametrize("isbn", ["12345X7890", "978013468599X", "9780134685992", "0306406153"])
def test_rejects_invalid_isbn(isbn):
    with pytest.raises(ValidationError) as error:
        CreateBook(title="Book", author="Author", year=2020, genre="Test", pages=1, isbn=isbn)
    assert error.value.errors()[0]["loc"] == ("isbn",)
