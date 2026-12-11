"""Portfolio value and profit or loss of a collection (US-03, BR-14)."""

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.collection import service as collection
from app.collection.models import CollectionItem
from app.pricing import service as pricing
from app.pricing.models import PriceSnapshot

ISTANBUL = ZoneInfo("Europe/Istanbul")
CENT = Decimal("0.01")


@dataclass(frozen=True)
class Totals:
    item_count: int
    purchase_price: Decimal
    current_value: Decimal

    @property
    def profit_loss(self) -> Decimal:
        return self.current_value - self.purchase_price


@dataclass(frozen=True)
class DayTotals:
    day: date
    purchase_price: Decimal
    current_value: Decimal


def today() -> date:
    """Days are calendar days in Istanbul, the time zone of the users."""
    return datetime.now(ISTANBUL).date()


def _local_day(moment: datetime) -> date:
    # SQLite returns naive datetimes; they are stored in UTC.
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo("UTC"))
    return moment.astimezone(ISTANBUL).date()


def portfolio(db: Session, owner_id: int) -> Totals:
    """Totals of the items the owner has now. A model with no price yet counts at its
    purchase price, so it adds zero profit or loss (BR-14)."""
    items = [i for i in collection.items_for_portfolio(db, owner_id) if i.removed_at is None]
    prices = pricing.latest_prices(db, (item.model_id for item in items))
    purchase = sum((item.purchase_price for item in items), Decimal("0"))
    current = sum((prices.get(item.model_id, item.purchase_price) for item in items), Decimal("0"))
    return Totals(len(items), purchase.quantize(CENT), current.quantize(CENT))


def _owned_on(item: CollectionItem, day: date) -> bool:
    """An item counts from the day it was added until the day before it was removed."""
    if _local_day(item.added_at) > day:
        return False
    return item.removed_at is None or _local_day(item.removed_at) > day


def history(db: Session, owner_id: int, start: date, end: date) -> list[DayTotals]:
    """One point per day from `start` to `end`. On each day an item is worth the latest price
    on or before that day, or its purchase price if there is none yet (BR-14)."""
    items = collection.items_for_portfolio(db, owner_id)
    model_ids = {item.model_id for item in items}

    prices: dict[int, list[tuple[date, Decimal]]] = defaultdict(list)
    if model_ids:
        rows = db.execute(
            select(PriceSnapshot.model_id, PriceSnapshot.price_date, PriceSnapshot.price_try)
            .where(PriceSnapshot.model_id.in_(model_ids), PriceSnapshot.price_date <= end)
            .order_by(PriceSnapshot.price_date)
        )
        for model_id, price_date, price_try in rows:
            prices[model_id].append((price_date, price_try))

    def price_on(model_id: int, day: date) -> Decimal | None:
        latest = None
        for price_date, price_try in prices[model_id]:
            if price_date > day:
                break
            latest = price_try
        return latest

    points = []
    day = start
    while day <= end:
        owned = [item for item in items if _owned_on(item, day)]
        purchase = sum((item.purchase_price for item in owned), Decimal("0"))
        current = Decimal("0")
        for item in owned:
            price = price_on(item.model_id, day)
            current += price if price is not None else item.purchase_price
        points.append(DayTotals(day, purchase.quantize(CENT), current.quantize(CENT)))
        day += timedelta(days=1)
    return points
