"""Business logic of the pricing module."""

import logging
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.pricing.models import ExchangeRate, PriceSnapshot
from app.pricing.providers import PriceProvider, ProviderError, RateProvider

log = logging.getLogger(__name__)

CENT = Decimal("0.01")
RATE_SOURCE = "tcmb"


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


def get_rate(db: Session, day: date) -> ExchangeRate | None:
    return db.get(ExchangeRate, day)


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


def rate_for_day(db: Session, day: date, rates: RateProvider) -> ExchangeRate | None:
    """The USD to TRY rate to use on `day`, stored once per day (ADR-003, decision 2).

    On weekends and holidays the central bank publishes no new rate, and when it cannot be
    reached the last known rate is reused; in both cases the rate is marked as stale.
    Returns None only when no rate has ever been fetched.
    """
    stored = db.get(ExchangeRate, day)
    if stored is not None and not stored.is_stale:
        return stored

    try:
        latest = rates.latest()
        value, stale = latest.usd_to_try, latest.published_on != day
    except ProviderError as exc:
        log.warning("Exchange rate for %s not fetched: %s", day, exc)
        if stored is not None:
            return stored
        previous = db.scalars(
            select(ExchangeRate)
            .where(ExchangeRate.rate_date < day)
            .order_by(ExchangeRate.rate_date.desc())
            .limit(1)
        ).first()
        if previous is None:
            return None
        value, stale = previous.usd_to_try, True

    row = stored or ExchangeRate(rate_date=day)
    row.usd_to_try = value
    row.source = RATE_SOURCE
    row.is_stale = stale
    row.fetched_at = datetime.now(UTC)
    db.add(row)
    db.flush()
    return row


def update_model_price(
    db: Session,
    model_id: int,
    search_keyword: str,
    prices: PriceProvider,
    rate: ExchangeRate | None,
    day: date,
) -> PriceSnapshot | None:
    """Fetch and store today's price of one model; return None and keep the last price when
    the source fails, gives no acceptable price, or a USD price cannot be converted."""
    try:
        quote = prices.quote(search_keyword)
    except ProviderError as exc:
        log.warning("Price of model %s not updated: %s", model_id, exc)
        return None
    if quote is None:
        return None

    price_usd: Decimal | None = None
    rate_date: date | None = None
    if quote.currency == "USD":
        if rate is None:
            log.warning("Price of model %s not updated: no exchange rate", model_id)
            return None
        price_usd = quote.amount
        price_try = (quote.amount * rate.usd_to_try).quantize(CENT, rounding=ROUND_HALF_UP)
        rate_date = rate.rate_date
    else:
        price_try = quote.amount

    # BR-15: one price per model per day; a second run on the same day updates the row.
    snapshot = db.scalars(
        select(PriceSnapshot).where(
            PriceSnapshot.model_id == model_id, PriceSnapshot.price_date == day
        )
    ).first() or PriceSnapshot(model_id=model_id, price_date=day)
    snapshot.price_usd = price_usd
    snapshot.price_try = price_try
    snapshot.rate_date = rate_date
    snapshot.source = quote.source
    snapshot.sample_size = quote.sample_size
    snapshot.fetched_at = datetime.now(UTC)
    db.add(snapshot)
    db.flush()
    return snapshot


def price_history(db: Session, model_id: int) -> list[PriceSnapshot]:
    """Every daily price of a model, oldest first."""
    return list(
        db.scalars(
            select(PriceSnapshot)
            .where(PriceSnapshot.model_id == model_id)
            .order_by(PriceSnapshot.price_date)
        )
    )
