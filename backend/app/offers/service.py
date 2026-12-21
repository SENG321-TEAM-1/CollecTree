"""Business logic of the offers module (US-09).

Rules (docs/architecture/domain-model.md):
- BR-04: removed items cannot be offered or targeted (404).
- BR-05: an item in a `PENDING` offer cannot be removed (checked via `is_in_pending_offer`).
- BR-06: an offer must contain at least one offered item or cash > 0 (400).
- BR-07: target item must be open for trade (409) and not owned by sender (403).
- BR-08: every offered item must belong to sender (403).
- BR-09: only `PENDING` offers can change status; receiver accepts/rejects, sender withdraws
  (403/409).
- BR-16: accepting cancels every other `PENDING` offer containing any of its items (`CANCELLED`).
- BR-17: accepting closes the target and offered items for trade (`open_for_trade = false`).
- BR-18: a target of a `PENDING` offer cannot be closed for trade (`is_target_of_pending_offer`).
"""

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import exists, or_, select, update
from sqlalchemy.orm import Session

from app.auth.models import User
from app.collection import service as collection
from app.core.errors import ProblemError
from app.offers.models import Offer, OfferItem

PENDING = "PENDING"
ACCEPTED = "ACCEPTED"
REJECTED = "REJECTED"
WITHDRAWN = "WITHDRAWN"
CANCELLED = "CANCELLED"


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


def _offered_item_ids_for_offers(db: Session, offer_ids: list[int]) -> dict[int, list[int]]:
    grouped: dict[int, list[int]] = {offer_id: [] for offer_id in offer_ids}
    if not offer_ids:
        return grouped
    stmt = (
        select(OfferItem.offer_id, OfferItem.item_id)
        .where(OfferItem.offer_id.in_(offer_ids))
        .order_by(OfferItem.offer_id.asc(), OfferItem.item_id.asc())
    )
    for offer_id, item_id in db.execute(stmt):
        grouped[offer_id].append(item_id)
    return grouped


def create_offer(
    db: Session,
    *,
    sender: User,
    target_item_id: int,
    offered_item_ids: list[int] | None = None,
    cash_amount: Decimal | None = None,
) -> tuple[Offer, list[int]]:
    """Create a PENDING offer after locking and validating the target and offered items."""
    offered_ids = list(dict.fromkeys(offered_item_ids or []))
    cash = cash_amount if cash_amount is not None else Decimal("0")

    if not offered_ids and cash <= 0:
        raise ProblemError(
            400,
            title="Empty offer",
            code="VALIDATION_ERROR",
            detail="Add at least one of your items or a cash amount.",
        )

    # Lock all involved active items in ascending id order to avoid races with removals or accepts.
    items = collection.lock_items(db, [target_item_id, *offered_ids], active_only=True)
    target = items.get(target_item_id)
    if target is None:
        raise ProblemError(404, code="ITEM_NOT_FOUND", detail="Target item does not exist.")
    for item_id in offered_ids:
        if item_id not in items:
            raise ProblemError(
                404, code="ITEM_NOT_FOUND", detail="One of the offered items does not exist."
            )

    if target.owner_id == sender.id:
        raise ProblemError(
            403, code="FORBIDDEN", detail="You cannot make an offer for your own item."
        )
    if not target.open_for_trade:
        raise ProblemError(
            409,
            title="Item not open for trade",
            code="ITEM_NOT_OPEN_FOR_TRADE",
            detail="This item is not open for trade.",
        )
    if any(items[item_id].owner_id != sender.id for item_id in offered_ids):
        raise ProblemError(403, code="FORBIDDEN", detail="Every offered item must belong to you.")

    offer = Offer(
        sender_id=sender.id,
        receiver_id=target.owner_id,
        target_item_id=target.id,
        cash_amount=cash,
        status=PENDING,
    )
    db.add(offer)
    db.flush()
    if offered_ids:
        db.add_all([OfferItem(offer_id=offer.id, item_id=item_id) for item_id in offered_ids])
    db.commit()
    db.refresh(offer)
    return offer, offered_ids


def list_my_offers(db: Session, user_id: int) -> list[tuple[Offer, list[int]]]:
    """List offers sent or received by `user_id`, newest first."""
    offers = list(
        db.scalars(
            select(Offer)
            .where(or_(Offer.sender_id == user_id, Offer.receiver_id == user_id))
            .order_by(Offer.created_at.desc(), Offer.id.desc())
        )
    )
    grouped = _offered_item_ids_for_offers(db, [offer.id for offer in offers])
    return [(offer, grouped[offer.id]) for offer in offers]


def update_offer_status(
    db: Session, *, user_id: int, offer_id: int, status: str
) -> tuple[Offer, list[int]]:
    """Accept, reject, or withdraw a PENDING offer (uml-diagrams.md, section 4)."""
    offer = db.get(Offer, offer_id)
    if offer is None:
        raise ProblemError(404, code="OFFER_NOT_FOUND", detail="This offer does not exist.")

    offered_ids = _offered_item_ids_for_offers(db, [offer.id])[offer.id]

    if status in (ACCEPTED, REJECTED):
        if user_id != offer.receiver_id:
            raise ProblemError(
                403,
                code="FORBIDDEN",
                detail="Only the receiver can accept or reject this offer.",
            )
    elif status == WITHDRAWN:
        if user_id != offer.sender_id:
            raise ProblemError(
                403,
                code="FORBIDDEN",
                detail="Only the sender can withdraw this offer.",
            )
    else:  # pragma: no cover - guarded by OfferAction Literal schema
        raise ProblemError(400, code="VALIDATION_ERROR", detail="Invalid offer status.")

    # Lock items in ascending id order before locking the offer row (prevent deadlocks).
    item_ids = sorted({offer.target_item_id, *offered_ids})
    collection.lock_items(db, item_ids, active_only=False)

    locked_offer = db.scalar(
        select(Offer)
        .where(Offer.id == offer_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )
    if locked_offer is None or locked_offer.status != PENDING:
        raise ProblemError(
            409,
            title="Offer is not pending",
            code="OFFER_NOT_PENDING",
            detail="This offer has already been answered.",
        )

    now = datetime.now(UTC)
    locked_offer.status = status
    locked_offer.closed_at = now

    if status == ACCEPTED:
        # BR-16: cancel every other PENDING offer that shares any target or offered item.
        overlapping_offer_ids = select(OfferItem.offer_id).where(OfferItem.item_id.in_(item_ids))
        db.execute(
            update(Offer)
            .where(
                Offer.id != locked_offer.id,
                Offer.status == PENDING,
                or_(
                    Offer.target_item_id.in_(item_ids),
                    Offer.id.in_(overlapping_offer_ids),
                ),
            )
            .values(status=CANCELLED, closed_at=now)
        )
        # BR-17: close all items of the accepted offer for trade in the same transaction.
        collection.close_for_trade(db, item_ids)

    db.commit()
    db.refresh(locked_offer)
    return locked_offer, offered_ids
