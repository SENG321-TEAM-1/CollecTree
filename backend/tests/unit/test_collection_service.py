"""Unit tests for collection.service.add_item (#74)."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog import service as catalog
from app.collection import service as collection
from app.core.db import Base
from app.core.errors import ProblemError
from app.core.security import hash_password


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


@pytest.mark.unit
def test_add_item_saves_collection_item(db: Session) -> None:
    user = User(
        username="ata_minigt",
        email="ata@collectree.dev",
        password_hash=hash_password("password123"),
    )
    db.add(user)
    ids = catalog.add_models(
        db,
        [
            catalog.NewModel(
                name="Nissan Skyline GT-R (R34)",
                brand="MiniGT",
                scale="1:64",
                search_keyword="mini gt skyline r34 (762,mgt00762)",
            )
        ],
    )
    db.commit()
    model_id = ids["mini gt skyline r34 (762,mgt00762)"]

    item, model = collection.add_item(
        db,
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        open_for_trade=True,
    )

    assert item.id is not None
    assert item.owner_id == user.id
    assert item.model_id == model_id
    assert item.purchase_price == Decimal("450.00")
    assert item.purchase_date == date(2026, 9, 14)
    assert item.open_for_trade is True
    assert model.id == model_id


@pytest.mark.unit
def test_add_item_missing_model_raises_404(db: Session) -> None:
    user = User(
        username="ata_minigt",
        email="ata@collectree.dev",
        password_hash=hash_password("password123"),
    )
    db.add(user)
    db.commit()

    with pytest.raises(ProblemError) as exc_info:
        collection.add_item(
            db,
            owner_id=user.id,
            model_id=999999,
            purchase_price=Decimal("450.00"),
            purchase_date=date(2026, 9, 14),
        )

    assert exc_info.value.status == 404
    assert exc_info.value.code == "MODEL_NOT_FOUND"
