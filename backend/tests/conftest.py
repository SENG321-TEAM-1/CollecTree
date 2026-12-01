"""Shared test fixtures.

This is the minimal setup of the backend skeleton (#141). The full test infrastructure
(a PostgreSQL test database, user and token fixtures, the mock price provider) comes with #146.
"""

import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Give the tests a JWT secret of a safe length unless one is already set.
os.environ.setdefault("JWT_SECRET", "test-secret-that-is-long-enough-for-hs256")
# Tests never start the daily price job in the background.
os.environ.setdefault("PRICE_JOB_ENABLED", "false")

import app.models  # noqa: E402, F401  (registers every table)
from app.core.db import Base, get_db  # noqa: E402
from app.main import create_app  # noqa: E402


@pytest.fixture
def db_session() -> Iterator[Session]:
    """An in-memory SQLite database with every table, enough for tests that do not need
    PostgreSQL features."""
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_db] = lambda: db_session
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
