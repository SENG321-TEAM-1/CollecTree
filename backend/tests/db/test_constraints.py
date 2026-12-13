"""The database itself enforces the rules in domain-model.md, section 2.1."""

from collections.abc import Iterator
from datetime import date

import pytest
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.messaging.models import Conversation
from app.offers.models import Offer
from app.pricing.models import PriceSnapshot

pytestmark = pytest.mark.db


@pytest.fixture
def db(migrated_db: Engine) -> Iterator[Session]:
    with Session(migrated_db) as session:
        yield session


def _user(name: str) -> User:
    return User(username=name, email=f"{name}@example.com", password_hash="x")


def _model() -> DiecastModel:
    return DiecastModel(name="Skyline R34", brand="MiniGT", scale="1:64", search_keyword="r34")


def test_email_is_unique_ignoring_case(db: Session) -> None:
    db.add(User(username="berke", email="Berke@Example.com", password_hash="x"))
    db.flush()
    db.add(User(username="other", email="berke@example.com", password_hash="x"))

    with pytest.raises(IntegrityError):
        db.flush()


def test_username_is_unique_ignoring_case(db: Session) -> None:
    db.add(User(username="Berke", email="a@example.com", password_hash="x"))
    db.flush()
    db.add(User(username="berke", email="b@example.com", password_hash="x"))

    with pytest.raises(IntegrityError):
        db.flush()


def test_new_item_defaults(db: Session) -> None:
    user, model = _user("berke"), _model()
    db.add_all([user, model])
    db.flush()
    item = CollectionItem(
        owner_id=user.id, model_id=model.id, purchase_price=10, purchase_date=date(2026, 11, 1)
    )
    db.add(item)
    db.flush()
    db.refresh(item)

    assert item.open_for_trade is False
    assert item.added_at is not None
    assert item.removed_at is None


def test_negative_purchase_price_is_refused(db: Session) -> None:
    user, model = _user("berke"), _model()
    db.add_all([user, model])
    db.flush()
    db.add(
        CollectionItem(
            owner_id=user.id, model_id=model.id, purchase_price=-1, purchase_date=date.today()
        )
    )

    with pytest.raises(IntegrityError):
        db.flush()


def test_one_price_per_model_per_day(db: Session) -> None:
    model = _model()
    db.add(model)
    db.flush()
    day = date(2026, 11, 30)
    db.add(PriceSnapshot(model_id=model.id, price_date=day, price_try=100, source="seed"))
    db.flush()
    db.add(PriceSnapshot(model_id=model.id, price_date=day, price_try=120, source="ebay"))

    with pytest.raises(IntegrityError):
        db.flush()


def test_conversation_users_must_be_ordered(db: Session) -> None:
    a, b = _user("ata"), _user("berke")
    db.add_all([a, b])
    db.flush()
    db.add(Conversation(user_a_id=max(a.id, b.id), user_b_id=min(a.id, b.id)))

    with pytest.raises(IntegrityError):
        db.flush()


@pytest.fixture
def item(db: Session) -> CollectionItem:
    owner, model = _user("berke"), _model()
    db.add_all([owner, model])
    db.flush()
    target = CollectionItem(
        owner_id=owner.id, model_id=model.id, purchase_price=10, purchase_date=date.today()
    )
    db.add(target)
    db.flush()
    return target


def test_offer_defaults_to_pending_without_cash(db: Session, item: CollectionItem) -> None:
    sender = _user("ata")
    db.add(sender)
    db.flush()
    offer = Offer(sender_id=sender.id, receiver_id=item.owner_id, target_item_id=item.id)
    db.add(offer)
    db.flush()
    db.refresh(offer)

    assert offer.status == "PENDING"
    assert offer.cash_amount == 0


def test_offer_to_oneself_is_refused(db: Session, item: CollectionItem) -> None:
    db.add(Offer(sender_id=item.owner_id, receiver_id=item.owner_id, target_item_id=item.id))

    with pytest.raises(IntegrityError):
        db.flush()


def test_unknown_offer_status_is_refused(db: Session, item: CollectionItem) -> None:
    sender = _user("ata")
    db.add(sender)
    db.flush()
    db.add(
        Offer(
            sender_id=sender.id,
            receiver_id=item.owner_id,
            target_item_id=item.id,
            status="SOLD",
        )
    )

    with pytest.raises(IntegrityError):
        db.flush()
