"""Business rules of the offers module that other modules use.

The collection router calls these checks, after it locks the item row, before it removes
an item (BR-05) or closes it for trade (BR-18) (C4 model, dependency rule 4). Until the
offers of US-09 exist, there are no `PENDING` offers, so both checks return `False`; the
rules are still enforced and tested (Sprint 3 planning decision).
"""

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.offers.models import Offer, OfferItem

PENDING = "PENDING"


def is_target_of_pending_offer(db: Session, item_id: int) -> bool:
    """BR-18: the item is the target of at least one `PENDING` offer."""
    query = select(exists().where(Offer.target_item_id == item_id, Offer.status == PENDING))
    return bool(db.scalar(query))


def is_in_pending_offer(db: Session, item_id: int) -> bool:
    """BR-05: the item is the target of, or offered in, at least one `PENDING` offer."""
    offered = exists().where(
        OfferItem.item_id == item_id,
        OfferItem.offer_id == Offer.id,
        Offer.status == PENDING,
    )
    return is_target_of_pending_offer(db, item_id) or bool(db.scalar(select(offered)))
