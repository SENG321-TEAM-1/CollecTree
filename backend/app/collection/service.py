"""Business logic of the collection module."""

from collections.abc import Iterable
from datetime import UTC, date, datetime
from decimal import Decimal

from sqlalchemy import func, select, update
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


def list_items(
    db: Session,
    owner_id: int,
    *,
    brand: str | None = None,
    scale: str | None = None,
    series: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[tuple[CollectionItem, DiecastModel]]:
    """List active (not removed) items of an owner, newest first, with optional model filters."""
    stmt = (
        select(CollectionItem, DiecastModel)
        .join(DiecastModel, CollectionItem.model_id == DiecastModel.id)
        .where(
            CollectionItem.owner_id == owner_id,
            CollectionItem.removed_at.is_(None),
        )
    )

    if brand and brand.strip():
        stmt = stmt.where(func.lower(DiecastModel.brand) == brand.strip().lower())
    if scale and scale.strip():
        stmt = stmt.where(func.lower(DiecastModel.scale) == scale.strip().lower())
    if series and series.strip():
        stmt = stmt.where(func.lower(DiecastModel.series) == series.strip().lower())

    stmt = (
        stmt.order_by(CollectionItem.added_at.desc(), CollectionItem.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return [(row[0], row[1]) for row in db.execute(stmt).all()]


def remove_item(db: Session, item: CollectionItem) -> None:
    """Remove an item from its owner's collection (US-07).

    The row stays with `removed_at` set (soft delete), so the portfolio history and the
    offers that point to the item stay readable (domain model, section 4).
    """
    item.removed_at = datetime.now(UTC)
    db.flush()


def lock_items(
    db: Session, item_ids: Iterable[int], *, active_only: bool = True
) -> dict[int, CollectionItem]:
    """Lock collection items in ascending id order so concurrent offers serialize safely."""
    ids = sorted(set(item_ids))
    if not ids:
        return {}
    stmt = select(CollectionItem).where(CollectionItem.id.in_(ids))
    if active_only:
        stmt = stmt.where(CollectionItem.removed_at.is_(None))
    stmt = stmt.order_by(CollectionItem.id.asc()).with_for_update()
    return {item.id: item for item in db.scalars(stmt)}


def close_for_trade(db: Session, item_ids: Iterable[int]) -> None:
    """Mark all items of an accepted offer as no longer open for trade (BR-17)."""
    ids = sorted(set(item_ids))
    if not ids:
        return
    db.execute(
        update(CollectionItem).where(CollectionItem.id.in_(ids)).values(open_for_trade=False)
    )
    db.flush()


def count_active_items(db: Session, owner_id: int) -> int:
    """Count active (not removed) items in a collector's collection."""
    stmt = (
        select(func.count())
        .select_from(CollectionItem)
        .where(
            CollectionItem.owner_id == owner_id,
            CollectionItem.removed_at.is_(None),
        )
    )
    return int(db.scalar(stmt) or 0)
