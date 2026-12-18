"""HTTP layer of the offers module (US-09)."""

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.db import get_db
from app.offers import service
from app.offers.models import Offer
from app.offers.schemas import NewOffer, OfferOut, UpdateOfferStatus

router = APIRouter(tags=["Offers"])


def _offer_out(offer: Offer, offered_ids: list[int], usernames: dict[int, str]) -> OfferOut:
    return OfferOut(
        id=offer.id,
        sender=usernames[offer.sender_id],
        receiver=usernames[offer.receiver_id],
        targetItemId=offer.target_item_id,
        offeredItemIds=offered_ids,
        cashAmount=float(offer.cash_amount),
        status=offer.status,
        createdAt=offer.created_at,
    )


@router.get(
    "/offers",
    operation_id="listMyOffers",
    response_model=list[OfferOut],
    summary="List offers I sent or received",
)
def list_my_offers(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[OfferOut]:
    rows = service.list_my_offers(db, user.id)
    user_ids = {uid for offer, _ in rows for uid in (offer.sender_id, offer.receiver_id)}
    usernames = auth_service.usernames_by_id(db, user_ids)
    return [_offer_out(offer, offered_ids, usernames) for offer, offered_ids in rows]


@router.post(
    "/offers",
    status_code=201,
    operation_id="createOffer",
    response_model=OfferOut,
    summary="Make an offer for another collector's item",
)
def create_offer(
    payload: NewOffer,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OfferOut:
    offer, offered_ids = service.create_offer(
        db,
        sender=user,
        target_item_id=payload.targetItemId,
        offered_item_ids=payload.offeredItemIds,
        cash_amount=payload.cashAmount,
    )
    usernames = auth_service.usernames_by_id(db, (offer.sender_id, offer.receiver_id))
    return _offer_out(offer, offered_ids, usernames)


@router.patch(
    "/offers/{offerId}",
    operation_id="updateOfferStatus",
    response_model=OfferOut,
    summary="Accept, reject, or withdraw an offer",
)
def update_offer_status(
    payload: UpdateOfferStatus,
    offer_id: int = Path(alias="offerId"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OfferOut:
    offer, offered_ids = service.update_offer_status(
        db,
        user_id=user.id,
        offer_id=offer_id,
        status=payload.status,
    )
    usernames = auth_service.usernames_by_id(db, (offer.sender_id, offer.receiver_id))
    return _offer_out(offer, offered_ids, usernames)
