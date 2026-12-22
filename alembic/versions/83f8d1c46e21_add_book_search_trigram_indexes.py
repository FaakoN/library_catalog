"""Replace book search indexes with PostgreSQL trigram indexes."""

from alembic import op

revision = "83f8d1c46e21"
down_revision = "04b4d89f240a"
branch_labels = None
depends_on = None

SEARCH_COLUMNS = ("title", "author", "genre")


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")

    for column in SEARCH_COLUMNS:
        op.create_index(
            f"ix_books_{column}_trgm",
            "books",
            [column],
            postgresql_using="gin",
            postgresql_ops={column: "gin_trgm_ops"},
        )
        op.drop_index(f"ix_books_{column}", table_name="books")


def downgrade() -> None:
    for column in SEARCH_COLUMNS:
        op.create_index(f"ix_books_{column}", "books", [column])
        op.drop_index(f"ix_books_{column}_trgm", table_name="books")
