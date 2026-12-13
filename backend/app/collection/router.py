"""HTTP layer of the collection module."""

from fastapi import APIRouter, Depends, Path, Query, Response
from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.auth.dependencies import get_current_user, get_optional_user
from app.auth.models import User
from app.catalog.models import DiecastModel
from app.catalog.schemas import DiecastModelOut
from app.collection import service
from app.collection.models import CollectionItem
from app.collection.schemas import CollectionItemOut, NewCollectionItem, UpdateCollectionItem
from app.core.db import get_db
from app.core.errors import ProblemError
from app.offers import service as offers
from app.pricing import service as pricing

router = APIRouter(tags=["Collection"])


def _owner_view(
    db: Session, item: CollectionItem, model: DiecastModel, owner: str
) -> CollectionItemOut:
    """An item as its owner sees it: with the purchase details and the current price."""
    current_price = pricing.latest_price(db, model.id)
    return CollectionItemOut(
        id=item.id,
        owner=owner,
        model=DiecastModelOut(
            id=model.id,
            name=model.name,
            brand=model.brand,
            scale=model.scale,
            series=model.series,
            currentPrice=float(current_price) if current_price is not None else None,
        ),
        openForTrade=item.open_for_trade,
        purchasePrice=float(item.purchase_price),
        purchaseDate=item.purchase_date,
    )


@router.get(
    "/users/{username}/items",
    operation_id="listUserItems",
    response_model=list[CollectionItemOut],
    response_model_exclude_unset=True,
    summary="List the items in a collector's collection",
)
def list_user_items(
    username: str,
    brand: str | None = None,
    scale: str | None = None,
    series: str | None = None,
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    viewer: User | None = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> list[CollectionItemOut]:
    owner = auth_service.get_user_by_username(db, username)
    if owner is None:
        raise ProblemError(404, code="USER_NOT_FOUND", detail="This user does not exist.")

    rows = service.list_items(
        db,
        owner.id,
        brand=brand,
        scale=scale,
        series=series,
        limit=limit,
        offset=offset,
    )
    prices = pricing.latest_prices(db, (model.id for _, model in rows))
    is_owner = viewer is not None and viewer.id == owner.id

    result: list[CollectionItemOut] = []
    for item, model in rows:
        model_out = DiecastModelOut(
            id=model.id,
            name=model.name,
            brand=model.brand,
            scale=model.scale,
            series=model.series,
            currentPrice=float(prices[model.id]) if model.id in prices else None,
        )
        if is_owner:
            result.append(
                CollectionItemOut(
                    id=item.id,
                    owner=owner.username,
                    model=model_out,
                    openForTrade=item.open_for_trade,
                    purchasePrice=float(item.purchase_price),
                    purchaseDate=item.purchase_date,
                )
            )
        else:
            result.append(
                CollectionItemOut(
                    id=item.id,
                    owner=owner.username,
                    model=model_out,
                    openForTrade=item.open_for_trade,
                )
            )
    return result


@router.post(
    "/items",
    status_code=201,
    operation_id="addItem",
    response_model=CollectionItemOut,
    summary="Add a model to my collection",
)
def add_item(
    body: NewCollectionItem,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CollectionItemOut:
    item, model = service.add_item(
        db,
        owner_id=user.id,
        model_id=body.modelId,
        purchase_price=body.purchasePrice,
        purchase_date=body.purchaseDate,
        open_for_trade=body.openForTrade,
    )
    return _owner_view(db, item, model, user.username)


@router.patch(
    "/items/{itemId}",
    operation_id="updateItem",
    response_model=CollectionItemOut,
    summary="Change the purchase details or trade status of my item",
)
def update_item(
    body: UpdateCollectionItem,
    item_id: int = Path(alias="itemId"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CollectionItemOut:
    item = service.get_owned_item_for_update(db, item_id=item_id, owner_id=user.id)

    # BR-18: an item that is the target of a pending offer stays open for trade. The item
    # row is locked above, so no offer can be created between this check and the change.
    closing = body.openForTrade is False and item.open_for_trade
    if closing and offers.is_target_of_pending_offer(db, item.id):
        raise ProblemError(
            409,
            code="ITEM_HAS_PENDING_OFFERS",
            title="Item has pending offers",
            detail="This item is the target of a pending offer, so it stays open for trade.",
        )

    item, model = service.update_item(
        db,
        item,
        purchase_price=body.purchasePrice,
        purchase_date=body.purchaseDate,
        open_for_trade=body.openForTrade,
    )
    return _owner_view(db, item, model, user.username)


@router.delete(
    "/items/{itemId}",
    status_code=204,
    operation_id="deleteItem",
    summary="Remove an item from my collection",
)
def delete_item(
    item_id: int = Path(alias="itemId"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    item = service.get_owned_item_for_update(db, item_id=item_id, owner_id=user.id)

    # BR-05: an item in a pending offer cannot be removed. The item row is locked above, so
    # no offer can be created between this check and the removal.
    if offers.is_in_pending_offer(db, item.id):
        raise ProblemError(
            409,
            code="ITEM_IN_PENDING_OFFER",
            title="Item is in a pending offer",
            detail="This item is part of a pending offer, so it cannot be removed.",
        )

    service.remove_item(db, item)
    return Response(status_code=204)
