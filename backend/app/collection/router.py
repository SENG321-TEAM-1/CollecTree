"""HTTP layer of the collection module."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.catalog.schemas import DiecastModelOut
from app.collection import service
from app.collection.schemas import CollectionItemOut, NewCollectionItem
from app.core.db import get_db
from app.pricing import service as pricing

router = APIRouter(tags=["Collection"])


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
