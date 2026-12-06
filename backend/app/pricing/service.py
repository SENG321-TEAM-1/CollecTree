"""Business logic of the pricing module."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.pricing.models import PriceSnapshot


@dataclass(frozen=True)
class SeedPrice:
    model_id: int
    price_try: Decimal
    price_date: date


def save_seed_prices(db: Session, prices: Iterable[SeedPrice]) -> int:
    """Store manually collected TRY prices (ADR-003 fallback). Seed prices have no USD value."""
    rows = [
        PriceSnapshot(
            model_id=price.model_id,
            price_date=price.price_date,
            price_try=price.price_try,
            source="seed",
        )
        for price in prices
    ]
    db.add_all(rows)
    db.flush()
    return len(rows)


def latest_prices(db: Session, model_ids: Iterable[int]) -> dict[int, Decimal]:
    """Return the most recent TRY market price for each requested model id."""
    ids = list(set(model_ids))
    if not ids:
        return {}

    stmt = (
        select(PriceSnapshot.model_id, PriceSnapshot.price_try)
        .where(PriceSnapshot.model_id.in_(ids))
        .order_by(PriceSnapshot.model_id.asc(), PriceSnapshot.price_date.desc())
    )
    prices: dict[int, Decimal] = {}
    for model_id, price_try in db.execute(stmt):
        if model_id not in prices:
            prices[model_id] = price_try
    return prices


def latest_price(db: Session, model_id: int) -> Decimal | None:
    """Return the most recent TRY market price of one model, or None if unavailable."""
    return latest_prices(db, [model_id]).get(model_id)
