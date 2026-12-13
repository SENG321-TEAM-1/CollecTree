"""Shared test fixtures."""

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
from app.auth.models import User  # noqa: E402
from app.core.db import Base, get_db  # noqa: E402
from app.core.security import create_access_token, hash_password  # noqa: E402
from app.main import create_app  # noqa: E402
from app.pricing.providers.fixed import MockPriceProvider  # noqa: E402


@pytest.fixture
def db_session() -> Iterator[Session]:
    """An in-memory SQLite session, enough for tests that do not need PostgreSQL features."""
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


@pytest.fixture
def user(db_session: Session) -> User:
    """A registered user with the password "password123"."""
    user = User(
        username="collector",
        email="collector@example.com",
        password_hash=hash_password("password123"),
    )
    db_session.add(user)
    db_session.flush()
    return user


@pytest.fixture
def auth_headers(user: User) -> dict[str, str]:
    """The Authorization header of `user`, for endpoints that need a login."""
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def price_provider() -> MockPriceProvider:
    """A mock price source with no prices; each test adds the quotes it needs."""
    return MockPriceProvider()
