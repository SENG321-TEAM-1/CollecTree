"""Fixtures for tests that need PostgreSQL. They are skipped when TEST_DATABASE_URL is not set.

Example: TEST_DATABASE_URL=postgresql+psycopg://collectree:change-me@localhost:5432/collectree_test
The database is emptied by these tests; never point it at a database with real data.
"""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from sqlalchemy import Engine, create_engine, text

from alembic import command
from app.core.config import get_settings

BACKEND_DIR = Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def pg_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not set")
    return url


@pytest.fixture
def alembic_config(pg_url: str, monkeypatch: pytest.MonkeyPatch) -> Iterator[Config]:
    monkeypatch.setenv("DATABASE_URL", pg_url)
    get_settings.cache_clear()
    try:
        yield Config(str(BACKEND_DIR / "alembic.ini"))
    finally:
        get_settings.cache_clear()


@pytest.fixture
def empty_db(pg_url: str) -> Engine:
    """A database with no tables at all."""
    engine = create_engine(pg_url)
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))
    return engine


@pytest.fixture
def migrated_db(empty_db: Engine, alembic_config: Config) -> Iterator[Engine]:
    command.upgrade(alembic_config, "head")
    yield empty_db
    empty_db.dispose()
