"""Business logic of the collection module."""

from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalog import service as catalog
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.errors import ProblemError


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
