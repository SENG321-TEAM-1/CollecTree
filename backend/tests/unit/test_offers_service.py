"""The pending-offer checks used by the collection router (BR-05, BR-18) on SQLite."""

from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, update
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.db import Base
from app.core.errors import ProblemError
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


@pytest.fixture
def trade_setup(db: Session) -> dict[str, object]:
    """Three users and open/closed items for testing offer creation and transitions."""
    berke = User(username="berke_u", email="berke_u@example.com", password_hash="x")
    ata = User(username="ata_u", email="ata_u@example.com", password_hash="x")
    kemal = User(username="kemal_u", email="kemal_u@example.com", password_hash="x")
    model = DiecastModel(name="GT3 RS", brand="MiniGT", scale="1:64", search_keyword="gt3rs")
    db.add_all([berke, ata, kemal, model])
    db.flush()

    def make_item(
        owner: User, *, open_for_trade: bool = True, removed: bool = False
    ) -> CollectionItem:
        return CollectionItem(
            owner_id=owner.id,
            model_id=model.id,
            purchase_price=Decimal("500"),
            purchase_date=date(2026, 11, 1),
            open_for_trade=open_for_trade,
            removed_at=datetime.now(UTC) if removed else None,
        )

    berke_open = make_item(berke, open_for_trade=True)
    berke_closed = make_item(berke, open_for_trade=False)
    berke_removed = make_item(berke, open_for_trade=True, removed=True)
    ata_item = make_item(ata, open_for_trade=True)
    kemal_item = make_item(kemal, open_for_trade=True)
    db.add_all([berke_open, berke_closed, berke_removed, ata_item, kemal_item])
    db.commit()
    return {
        "berke": berke,
        "ata": ata,
        "kemal": kemal,
        "berke_open": berke_open,
        "berke_closed": berke_closed,
        "berke_removed": berke_removed,
        "ata_item": ata_item,
        "kemal_item": kemal_item,
    }


def test_create_offer_rejects_empty_own_closed_removed_and_foreign_items(
    db: Session, trade_setup: dict[str, object]
) -> None:
    ata: User = trade_setup["ata"]  # type: ignore[assignment]
    berke_open: CollectionItem = trade_setup["berke_open"]  # type: ignore[assignment]
    berke_closed: CollectionItem = trade_setup["berke_closed"]  # type: ignore[assignment]
    berke_removed: CollectionItem = trade_setup["berke_removed"]  # type: ignore[assignment]
    ata_item: CollectionItem = trade_setup["ata_item"]  # type: ignore[assignment]
    kemal_item: CollectionItem = trade_setup["kemal_item"]  # type: ignore[assignment]

    with pytest.raises(ProblemError) as empty_err:
        service.create_offer(db, sender=ata, target_item_id=berke_open.id)
    assert empty_err.value.status == 400

    with pytest.raises(ProblemError) as own_err:
        service.create_offer(db, sender=ata, target_item_id=ata_item.id, cash_amount=Decimal("100"))
    assert own_err.value.status == 403

    with pytest.raises(ProblemError) as closed_err:
        service.create_offer(
            db, sender=ata, target_item_id=berke_closed.id, cash_amount=Decimal("100")
        )
    assert closed_err.value.status == 409
    assert closed_err.value.code == "ITEM_NOT_OPEN_FOR_TRADE"

    with pytest.raises(ProblemError) as removed_err:
        service.create_offer(
            db, sender=ata, target_item_id=berke_removed.id, cash_amount=Decimal("100")
        )
    assert removed_err.value.status == 404

    with pytest.raises(ProblemError) as foreign_err:
        service.create_offer(
            db, sender=ata, target_item_id=berke_open.id, offered_item_ids=[kemal_item.id]
        )
    assert foreign_err.value.status == 403


def test_accepting_offer_cancels_overlapping_offers_and_closes_items(
    db: Session, trade_setup: dict[str, object]
) -> None:
    ata: User = trade_setup["ata"]  # type: ignore[assignment]
    berke: User = trade_setup["berke"]  # type: ignore[assignment]
    kemal: User = trade_setup["kemal"]  # type: ignore[assignment]
    berke_open: CollectionItem = trade_setup["berke_open"]  # type: ignore[assignment]
    ata_item: CollectionItem = trade_setup["ata_item"]  # type: ignore[assignment]
    kemal_item: CollectionItem = trade_setup["kemal_item"]  # type: ignore[assignment]

    accepted_offer, _ = service.create_offer(
        db,
        sender=ata,
        target_item_id=berke_open.id,
        offered_item_ids=[ata_item.id],
        cash_amount=Decimal("150.00"),
    )
    competing_on_target, _ = service.create_offer(
        db,
        sender=kemal,
        target_item_id=berke_open.id,
        cash_amount=Decimal("700.00"),
    )
    competing_on_offered, _ = service.create_offer(
        db,
        sender=kemal,
        target_item_id=ata_item.id,
        offered_item_ids=[kemal_item.id],
    )

    updated, ids = service.update_offer_status(
        db, user_id=berke.id, offer_id=accepted_offer.id, status="ACCEPTED"
    )
    assert updated.status == "ACCEPTED"
    assert updated.closed_at is not None
    assert ids == [ata_item.id]

    db.refresh(competing_on_target)
    db.refresh(competing_on_offered)
    db.refresh(berke_open)
    db.refresh(ata_item)
    db.refresh(kemal_item)

    assert competing_on_target.status == "CANCELLED"
    assert competing_on_offered.status == "CANCELLED"
    assert berke_open.open_for_trade is False
    assert ata_item.open_for_trade is False
    assert kemal_item.open_for_trade is True

    with pytest.raises(ProblemError) as already_answered:
        service.update_offer_status(
            db, user_id=berke.id, offer_id=competing_on_target.id, status="REJECTED"
        )
    assert already_answered.value.status == 409
    assert already_answered.value.code == "OFFER_NOT_PENDING"


def test_concurrent_status_change_after_initial_read_returns_409(
    db: Session, trade_setup: dict[str, object], monkeypatch: pytest.MonkeyPatch
) -> None:
    """Locked offer query refreshes identity-map state modified before row lock completes."""
    berke: User = trade_setup["berke"]  # type: ignore[assignment]
    ata: User = trade_setup["ata"]  # type: ignore[assignment]
    berke_open: CollectionItem = trade_setup["berke_open"]  # type: ignore[assignment]

    offer, _ = service.create_offer(
        db, sender=ata, target_item_id=berke_open.id, cash_amount=Decimal("250.00")
    )

    real_lock_items = service.collection.lock_items

    def _simulate_concurrent_cancel(
        session: Session, item_ids: list[int], *, active_only: bool = True
    ) -> dict[int, CollectionItem]:
        result = real_lock_items(session, item_ids, active_only=active_only)
        # Update DB row without updating session identity map (mimics another committed tx).
        session.execute(
            update(Offer)
            .where(Offer.id == offer.id)
            .values(status="CANCELLED")
            .execution_options(synchronize_session=False)
        )
        return result

    monkeypatch.setattr(service.collection, "lock_items", _simulate_concurrent_cancel)

    with pytest.raises(ProblemError) as exc:
        service.update_offer_status(db, user_id=berke.id, offer_id=offer.id, status="ACCEPTED")
    assert exc.value.status == 409
    assert exc.value.code == "OFFER_NOT_PENDING"
