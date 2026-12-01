"""The daily rate and the price update of one model (ADR-003; BR-15) on SQLite."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.catalog.models import DiecastModel
from app.core.db import Base
from app.pricing import service
from app.pricing.models import ExchangeRate, PriceSnapshot
from app.pricing.providers import PriceQuote, ProviderError, Rate
from app.pricing.providers.fixed import MockPriceProvider, MockRateProvider

pytestmark = pytest.mark.unit

MONDAY = date(2026, 11, 30)
TUESDAY = date(2026, 12, 1)
SATURDAY = date(2026, 12, 5)
FRIDAY = date(2026, 12, 4)


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def model_id(db: Session) -> int:
    model = DiecastModel(name="R34", brand="MiniGT", scale="1:64", search_keyword="r34")
    db.add(model)
    db.flush()
    return model.id


def _rates(day: date, value: str) -> MockRateProvider:
    return MockRateProvider(Rate(day, Decimal(value)))


# ---------------------------------------------------------------- exchange rate


def test_rate_published_today_is_stored_as_fresh(db: Session) -> None:
    rate = service.rate_for_day(db, TUESDAY, _rates(TUESDAY, "42.5126"))

    assert rate is not None
    assert (rate.rate_date, rate.usd_to_try, rate.is_stale) == (
        TUESDAY,
        Decimal("42.5126"),
        False,
    )
    assert rate.source == "tcmb"


def test_fresh_rate_of_the_day_is_not_fetched_again(db: Session) -> None:
    service.rate_for_day(db, TUESDAY, _rates(TUESDAY, "42.5126"))

    rate = service.rate_for_day(db, TUESDAY, MockRateProvider(None))

    assert rate is not None
    assert rate.usd_to_try == Decimal("42.5126")


def test_weekend_reuses_the_last_published_rate_as_stale(db: Session) -> None:
    rate = service.rate_for_day(db, SATURDAY, _rates(FRIDAY, "42.9"))

    assert rate is not None
    assert (rate.rate_date, rate.usd_to_try, rate.is_stale) == (SATURDAY, Decimal("42.9"), True)


def test_unreachable_bank_reuses_the_last_stored_rate_as_stale(db: Session) -> None:
    service.rate_for_day(db, MONDAY, _rates(MONDAY, "42.4"))

    rate = service.rate_for_day(db, TUESDAY, MockRateProvider(None))

    assert rate is not None
    assert (rate.rate_date, rate.usd_to_try, rate.is_stale) == (TUESDAY, Decimal("42.4"), True)


def test_stale_rate_is_replaced_when_the_bank_answers_later_that_day(db: Session) -> None:
    service.rate_for_day(db, MONDAY, _rates(MONDAY, "42.4"))
    service.rate_for_day(db, TUESDAY, MockRateProvider(None))

    rate = service.rate_for_day(db, TUESDAY, _rates(TUESDAY, "42.5"))

    assert rate is not None
    assert (rate.usd_to_try, rate.is_stale) == (Decimal("42.5"), False)
    assert len(db.scalars(select(ExchangeRate)).all()) == 2


def test_stale_rate_is_kept_when_the_bank_still_does_not_answer(db: Session) -> None:
    service.rate_for_day(db, MONDAY, _rates(MONDAY, "42.4"))
    first = service.rate_for_day(db, TUESDAY, MockRateProvider(None))

    again = service.rate_for_day(db, TUESDAY, MockRateProvider(None))

    assert again is first


def test_no_rate_at_all_gives_none(db: Session) -> None:
    assert service.rate_for_day(db, TUESDAY, MockRateProvider(None)) is None


# ---------------------------------------------------------------- price of one model


def _rate_row(db: Session) -> ExchangeRate:
    rate = service.rate_for_day(db, TUESDAY, _rates(TUESDAY, "42.5126"))
    assert rate is not None
    return rate


def _update(
    db: Session, model_id: int, result: PriceQuote | Exception | None, rate: ExchangeRate | None
) -> PriceSnapshot | None:
    return service.update_model_price(
        db, model_id, "r34", MockPriceProvider({"r34": result}), rate, TUESDAY
    )


def test_usd_price_is_converted_to_try_with_the_daily_rate(db: Session, model_id: int) -> None:
    snapshot = _update(db, model_id, PriceQuote(Decimal("20.00"), "USD", "ebay", 12), _rate_row(db))

    assert snapshot is not None
    assert snapshot.price_usd == Decimal("20.00")
    assert snapshot.price_try == Decimal("850.25")  # 20.00 x 42.5126, rounded to cents
    assert snapshot.rate_date == TUESDAY
    assert (snapshot.source, snapshot.sample_size, snapshot.price_date) == ("ebay", 12, TUESDAY)


def test_try_price_is_stored_without_usd_and_rate(db: Session, model_id: int) -> None:
    snapshot = _update(db, model_id, PriceQuote(Decimal("850.00"), "TRY", "seed"), None)

    assert snapshot is not None
    assert (snapshot.price_try, snapshot.price_usd, snapshot.rate_date) == (
        Decimal("850.00"),
        None,
        None,
    )


@pytest.mark.parametrize(
    "result",
    [None, ProviderError("eBay is down")],
    ids=["no acceptable price", "source failed"],
)
def test_last_price_is_kept_when_there_is_no_new_price(
    db: Session, model_id: int, result: Exception | None
) -> None:
    db.add(PriceSnapshot(model_id=model_id, price_date=MONDAY, price_try=800, source="seed"))
    db.flush()

    assert _update(db, model_id, result, _rate_row(db)) is None

    prices = db.scalars(select(PriceSnapshot)).all()
    assert [(p.price_date, p.price_try) for p in prices] == [(MONDAY, Decimal("800"))]


def test_usd_price_without_a_rate_is_not_stored(db: Session, model_id: int) -> None:
    assert _update(db, model_id, PriceQuote(Decimal("20"), "USD", "ebay", 5), None) is None
    assert db.scalars(select(PriceSnapshot)).all() == []


def test_second_update_on_the_same_day_replaces_the_price(db: Session, model_id: int) -> None:
    rate = _rate_row(db)
    _update(db, model_id, PriceQuote(Decimal("20.00"), "USD", "ebay", 5), rate)

    _update(db, model_id, PriceQuote(Decimal("900.00"), "TRY", "seed"), rate)

    snapshot = db.scalars(select(PriceSnapshot)).one()
    assert (snapshot.price_try, snapshot.price_usd, snapshot.source, snapshot.sample_size) == (
        Decimal("900.00"),
        None,
        "seed",
        None,
    )
