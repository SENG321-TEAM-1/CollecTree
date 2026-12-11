"""Business logic of the collection module."""

from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.catalog import service as catalog
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.errors import ProblemError


def items_for_portfolio(db: Session, owner_id: int) -> list[CollectionItem]:
    """Every item the owner has had, removed ones included, for the portfolio (BR-14)."""
    return list(
        db.scalars(
            select(CollectionItem)
            .where(CollectionItem.owner_id == owner_id)
            .order_by(CollectionItem.id)
        )
    )


def add_item(
    db: Session,
    *,
    owner_id: int,
    model_id: int,
    purchase_price: Decimal,
    purchase_date: date,
    open_for_trade: bool = False,
) -> tuple[CollectionItem, DiecastModel]:
    """Add a catalogue model to a user's collection (US-02)."""
    model = catalog.get_model(db, model_id)
    if model is None:
        raise ProblemError(
            404,
            code="MODEL_NOT_FOUND",
            detail="This model is not in the catalogue.",
        )

    item = CollectionItem(
        owner_id=owner_id,
        model_id=model.id,
        purchase_price=purchase_price,
        purchase_date=purchase_date,
        open_for_trade=open_for_trade,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item, model


def get_owned_item_for_update(db: Session, *, item_id: int, owner_id: int) -> CollectionItem:
    """Lock an item of the collection for a change by its owner (US-10).

    The row lock keeps the pending-offer check of the router valid until the change is
    saved (C4 model, dependency rule 4). A removed item counts as missing.
    """
    item = db.scalar(
        select(CollectionItem)
        .where(CollectionItem.id == item_id, CollectionItem.removed_at.is_(None))
        .with_for_update()
    )
    if item is None:
        raise ProblemError(404, code="ITEM_NOT_FOUND", detail="This item does not exist.")
    if item.owner_id != owner_id:
        raise ProblemError(
            403, code="NOT_ITEM_OWNER", detail="Only the owner can change this item."
        )
    return item


def update_item(
    db: Session,
    item: CollectionItem,
    *,
    purchase_price: Decimal | None = None,
    purchase_date: date | None = None,
    open_for_trade: bool | None = None,
) -> tuple[CollectionItem, DiecastModel]:
    """Change only the given fields of an item; the model never changes (BR-19)."""
    if purchase_price is not None:
        item.purchase_price = purchase_price
    if purchase_date is not None:
        item.purchase_date = purchase_date
    if open_for_trade is not None:
        item.open_for_trade = open_for_trade
    db.flush()
    model = catalog.get_model(db, item.model_id)
    assert model is not None  # the foreign key guarantees the model
    return item, model
