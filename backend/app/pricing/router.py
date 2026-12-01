"""HTTP layer of the pricing module."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.catalog import service as catalog
from app.core.db import get_db
from app.core.errors import ProblemError
from app.pricing import service
from app.pricing.schemas import PricePoint

router = APIRouter(tags=["Pricing"])


@router.get(
    "/models/{modelId}/prices",
    operation_id="getPriceHistory",
    response_model=list[PricePoint],
    summary="Get the market price history of a model",
)
def get_price_history(modelId: int, db: Session = Depends(get_db)) -> list[PricePoint]:  # noqa: N803
    if catalog.get_model(db, modelId) is None:
        raise ProblemError(
            404, code="MODEL_NOT_FOUND", detail="This model is not in the catalogue."
        )
    return [
        PricePoint(date=snapshot.price_date, price=float(snapshot.price_try))
        for snapshot in service.price_history(db, modelId)
    ]
