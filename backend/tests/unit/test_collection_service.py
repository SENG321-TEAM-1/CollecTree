"""Unit tests for collection.service.add_item (#74)."""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog import service as catalog
from app.collection import service as collection
from app.collection.models import CollectionItem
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


@pytest.mark.unit
def test_list_items_excludes_removed_filters_and_orders_newest_first(db: Session) -> None:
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
                series=None,
                search_keyword="mini gt skyline r34 (762,mgt00762)",
            ),
            catalog.NewModel(
                name="'71 Datsun Bluebird 510 Wagon",
                brand="Hot Wheels",
                scale="1:64",
                series="Car Culture Japan Historics",
                search_keyword="hot wheels japan historics datsun 510 wagon",
            ),
        ],
    )
    db.flush()

    older = CollectionItem(
        owner_id=user.id,
        model_id=ids["mini gt skyline r34 (762,mgt00762)"],
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        added_at=datetime(2026, 11, 1, 10, 0, tzinfo=UTC),
    )
    newer = CollectionItem(
        owner_id=user.id,
        model_id=ids["hot wheels japan historics datsun 510 wagon"],
        purchase_price=Decimal("1150.00"),
        purchase_date=date(2026, 10, 1),
        added_at=datetime(2026, 11, 2, 10, 0, tzinfo=UTC),
    )
    removed = CollectionItem(
        owner_id=user.id,
        model_id=ids["mini gt skyline r34 (762,mgt00762)"],
        purchase_price=Decimal("400.00"),
        purchase_date=date(2026, 8, 1),
        added_at=datetime(2026, 11, 3, 10, 0, tzinfo=UTC),
        removed_at=datetime(2026, 11, 4, 10, 0, tzinfo=UTC),
    )
    db.add_all([older, newer, removed])
    db.commit()

    all_active = collection.list_items(db, user.id)
    assert [item.id for item, _ in all_active] == [newer.id, older.id]

    filtered = collection.list_items(
        db, user.id, brand="hot wheels", scale="1:64", series="car culture japan historics"
    )
    assert len(filtered) == 1
    assert filtered[0][0].id == newer.id
    assert filtered[0][1].brand == "Hot Wheels"
