"""Business logic of the pricing module."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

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
