import os

# Fast tests import the app without connecting to a database.
if os.getenv("RUN_POSTGRES_TESTS") != "1":
    os.environ.setdefault(
        "DATABASE_URL", "postgresql+asyncpg://test:test@localhost:5432/test"
    )
    os.environ.setdefault("ENVIRONMENT", "development")
