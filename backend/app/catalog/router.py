"""HTTP layer of the catalog module."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.catalog import service
from app.catalog.schemas import DiecastModelOut
from app.core.db import get_db
from app.pricing import service as pricing

router = APIRouter(tags=["Catalog"])


@router.get(
    "/models",
    operation_id="searchModels",
    response_model=list[DiecastModelOut],
    summary="Search diecast models in the shared catalogue",
)
def search_models(
    q: str | None = None,
    brand: str | None = None,
    scale: str | None = None,
    series: str | None = None,
    limit: int = Query(default=20, ge=1, le=50),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
) -> list[DiecastModelOut]:
    models = service.search_models(
        db,
        q=q,
        brand=brand,
        scale=scale,
        series=series,
        limit=limit,
        offset=offset,
    )
    prices = pricing.latest_prices(db, (m.id for m in models))
    return [
        DiecastModelOut(
            id=model.id,
            name=model.name,
            brand=model.brand,
            scale=model.scale,
            series=model.series,
            currentPrice=float(prices[model.id]) if model.id in prices else None,
        )
        for model in models
    ]
