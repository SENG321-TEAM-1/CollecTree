"""Unit tests for users.service.get_public_profile (#62)."""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog import service as catalog
from app.collection.models import CollectionItem
from app.core.db import Base
from app.core.errors import ProblemError
from app.core.security import hash_password
from app.users import service as users

pytestmark = pytest.mark.unit


@pytest.fixture
def db() -> Session:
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


def _add_user(db: Session, username: str = "ata_minigt", email: str = "ata@collectree.dev") -> User:
    user = User(
        username=username,
        email=email,
        password_hash=hash_password("password123"),
    )
    db.add(user)
    db.flush()
    return user


def test_get_public_profile_counts_only_active_items(db: Session) -> None:
    user = _add_user(db)
    ids = catalog.add_models(
        db,
        [
            catalog.NewModel(
                name="Nissan Skyline GT-R (R34)",
                brand="MiniGT",
                scale="1:64",
                search_keyword="mini gt skyline r34",
            ),
        ],
    )
    model_id = ids["mini gt skyline r34"]
    active = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        added_at=datetime(2026, 11, 1, 10, 0, tzinfo=UTC),
    )
    removed = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("400.00"),
        purchase_date=date(2026, 8, 1),
        added_at=datetime(2026, 11, 2, 10, 0, tzinfo=UTC),
        removed_at=datetime(2026, 11, 3, 10, 0, tzinfo=UTC),
    )
    db.add_all([active, removed])
    db.commit()

    profile = users.get_public_profile(db, "ata_minigt")

    assert profile.id == user.id
    assert profile.username == "ata_minigt"
    assert profile.itemCount == 1
    assert set(profile.model_dump()) == {"id", "username", "itemCount"}


def test_get_public_profile_returns_zero_and_ignores_case(db: Session) -> None:
    user = _add_user(db, username="cagri_dev", email="cagri@collectree.dev")
    db.commit()

    profile = users.get_public_profile(db, "CAGRI_DEV")

    assert profile.id == user.id
    assert profile.username == "cagri_dev"
    assert profile.itemCount == 0


def test_get_public_profile_raises_404_for_unknown_user(db: Session) -> None:
    with pytest.raises(ProblemError) as exc_info:
        users.get_public_profile(db, "nobody_here")

    assert exc_info.value.status == 404
    assert exc_info.value.code == "USER_NOT_FOUND"
