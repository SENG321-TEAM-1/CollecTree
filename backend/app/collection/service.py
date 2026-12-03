"""Business logic of the collection module."""

from datetime import date
from decimal import Decimal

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
