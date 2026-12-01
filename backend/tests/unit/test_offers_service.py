"""The pending-offer checks used by the collection service (BR-05, BR-18) on SQLite."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.db import Base
from app.offers import service
from app.offers.models import Offer, OfferItem

pytestmark = pytest.mark.unit


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def items(db: Session) -> dict[str, int]:
    """Two users with one item each: Ata targets Berke's item and offers his own."""
    berke = User(username="berke", email="berke@example.com", password_hash="x")
    ata = User(username="ata", email="ata@example.com", password_hash="x")
    model = DiecastModel(name="R34", brand="MiniGT", scale="1:64", search_keyword="r34")
    db.add_all([berke, ata, model])
    db.flush()

    def item(owner: User) -> CollectionItem:
        return CollectionItem(
            owner_id=owner.id,
            model_id=model.id,
            purchase_price=Decimal("300"),
            purchase_date=date(2026, 11, 1),
        )

    target, offered, other = item(berke), item(ata), item(ata)
    db.add_all([target, offered, other])
    db.flush()
    return {
        "berke": berke.id,
        "ata": ata.id,
        "target": target.id,
        "offered": offered.id,
        "other": other.id,
    }


def _offer(db: Session, items: dict[str, int], status: str) -> None:
    offer = Offer(
        sender_id=items["ata"],
        receiver_id=items["berke"],
        target_item_id=items["target"],
        status=status,
    )
    db.add(offer)
    db.flush()
    db.add(OfferItem(offer_id=offer.id, item_id=items["offered"]))
    db.flush()


def test_no_offers_means_no_pending_offer(db: Session, items: dict[str, int]) -> None:
    for name in ("target", "offered", "other"):
        assert service.is_in_pending_offer(db, items[name]) is False
        assert service.is_target_of_pending_offer(db, items[name]) is False


def test_pending_offer_blocks_the_target_and_the_offered_item(
    db: Session, items: dict[str, int]
) -> None:
    _offer(db, items, "PENDING")

    assert service.is_in_pending_offer(db, items["target"]) is True
    assert service.is_in_pending_offer(db, items["offered"]) is True
    assert service.is_in_pending_offer(db, items["other"]) is False


def test_only_the_target_counts_for_closing_for_trade(db: Session, items: dict[str, int]) -> None:
    _offer(db, items, "PENDING")

    assert service.is_target_of_pending_offer(db, items["target"]) is True
    assert service.is_target_of_pending_offer(db, items["offered"]) is False


@pytest.mark.parametrize("status", ["ACCEPTED", "REJECTED", "WITHDRAWN", "CANCELLED"])
def test_answered_offers_do_not_block(db: Session, items: dict[str, int], status: str) -> None:
    _offer(db, items, status)

    assert service.is_in_pending_offer(db, items["target"]) is False
    assert service.is_in_pending_offer(db, items["offered"]) is False
    assert service.is_target_of_pending_offer(db, items["target"]) is False
