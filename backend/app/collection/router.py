"""HTTP layer of the collection module."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.auth.dependencies import get_current_user, get_optional_user
from app.auth.models import User
from app.catalog.schemas import DiecastModelOut
from app.collection import service
from app.collection.schemas import CollectionItemOut, NewCollectionItem
from app.core.db import get_db
from app.core.errors import ProblemError
from app.pricing import service as pricing

router = APIRouter(tags=["Collection"])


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
    current_price = pricing.latest_price(db, model.id)
    return CollectionItemOut(
        id=item.id,
        owner=user.username,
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
