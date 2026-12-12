"""The daily price job: every model priced once, failures kept local (NFR-REL-01, NFR-REL-02)."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.catalog.models import DiecastModel
from app.core.config import Settings
from app.core.db import Base
from app.pricing import job, service
from app.pricing.job import JobSummary, run_price_job
from app.pricing.models import ExchangeRate, PriceSnapshot
from app.pricing.providers import PriceQuote, ProviderError, Rate
from app.pricing.providers.fixed import MockPriceProvider, MockRateProvider
from app.pricing.scheduler import JOB_ID, create_scheduler

pytestmark = pytest.mark.unit

DAY = date(2026, 12, 1)


@pytest.fixture
def engine() -> Iterator[Engine]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db, db.begin():
        db.add_all(
            DiecastModel(name=k, brand="MiniGT", scale="1:64", search_keyword=k)
            for k in ("a", "b", "c", "d")
        )
    yield engine
    engine.dispose()


def _usd(amount: str) -> PriceQuote:
    return PriceQuote(Decimal(amount), "USD", "ebay", 7)


def _prices(engine: Engine) -> dict[str, Decimal]:
    with Session(engine) as db:
        rows = db.execute(
            select(DiecastModel.search_keyword, PriceSnapshot.price_try).join(
                PriceSnapshot, PriceSnapshot.model_id == DiecastModel.id
            )
        )
        return {keyword: price for keyword, price in rows}


def test_each_model_is_priced_and_failures_do_not_stop_the_job(engine: Engine) -> None:
    prices = MockPriceProvider({"a": _usd("10.00"), "b": None, "c": ProviderError("timeout")})

    summary = run_price_job(
        sessionmaker(engine), prices, MockRateProvider(Rate(DAY, Decimal("50"))), DAY
    )

    assert summary == JobSummary(updated=1, kept=3, failed=0)
    assert prices.calls == ["a", "b", "c", "d"]
    assert _prices(engine) == {"a": Decimal("500.00")}


def test_unexpected_error_of_one_model_is_counted_and_the_job_goes_on(engine: Engine) -> None:
    prices = MockPriceProvider({"a": RuntimeError("bug"), "b": _usd("2.00")})

    summary = run_price_job(
        sessionmaker(engine), prices, MockRateProvider(Rate(DAY, Decimal("50"))), DAY
    )

    assert summary == JobSummary(updated=1, kept=2, failed=1)
    assert _prices(engine) == {"b": Decimal("100.00")}


def test_rate_is_fetched_once_per_run(engine: Engine) -> None:
    calls: list[str] = []

    class CountingRates(MockRateProvider):
        def latest(self) -> Rate:
            calls.append("latest")
            return super().latest()

    prices = MockPriceProvider({k: _usd("1") for k in "abcd"})
    run_price_job(
        sessionmaker(engine), prices, CountingRates(Rate(date(2026, 11, 30), Decimal("50"))), DAY
    )

    assert calls == ["latest"]
    with Session(engine) as db:
        assert db.get(ExchangeRate, DAY).is_stale is True


def test_without_any_rate_usd_prices_are_kept_and_try_prices_are_stored(engine: Engine) -> None:
    prices = MockPriceProvider({"a": _usd("10"), "b": PriceQuote(Decimal("850"), "TRY", "seed")})

    summary = run_price_job(sessionmaker(engine), prices, MockRateProvider(None), DAY)

    assert summary == JobSummary(updated=1, kept=3, failed=0)
    assert _prices(engine) == {"b": Decimal("850.00")}


def test_running_twice_on_one_day_keeps_one_price_per_model(engine: Engine) -> None:
    rates = MockRateProvider(Rate(DAY, Decimal("50")))
    run_price_job(sessionmaker(engine), MockPriceProvider({"a": _usd("10")}), rates, DAY)

    run_price_job(sessionmaker(engine), MockPriceProvider({"a": _usd("12")}), rates, DAY)

    assert _prices(engine) == {"a": Decimal("600.00")}


def test_run_once_uses_the_configured_sources(
    engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: dict[str, object] = {}

    def fake_run(factory: object, prices: object, rates: object, day: date) -> JobSummary:
        seen.update(prices=prices, rates=rates, day=day)
        return JobSummary(0, 0, 0)

    monkeypatch.setattr(job, "run_price_job", fake_run)
    monkeypatch.setattr(job, "get_session_factory", lambda: sessionmaker(engine))

    job.run_once()

    assert type(seen["prices"]).__name__ == "SeedPriceProvider"
    assert type(seen["rates"]).__name__ == "TcmbRateProvider"
    assert seen["day"] == job.today()


def test_scheduler_runs_the_job_every_day_at_the_configured_hour() -> None:
    settings = Settings(_env_file=None, price_job_hour=16, price_job_timezone="Europe/Istanbul")

    scheduled = create_scheduler(settings).get_job(JOB_ID)

    assert scheduled is not None
    assert str(scheduled.trigger) == "cron[hour='16', minute='0']"
    assert str(scheduled.trigger.timezone) == "Europe/Istanbul"


def test_service_price_history_is_oldest_first(engine: Engine) -> None:
    with Session(engine) as db, db.begin():
        model_id = db.scalars(select(DiecastModel.id)).first()
        for day, price in [(date(2026, 12, 2), 2), (date(2026, 11, 30), 1)]:
            db.add(PriceSnapshot(model_id=model_id, price_date=day, price_try=price, source="seed"))
    with Session(engine) as db:
        history = service.price_history(db, model_id)

    assert [p.price_try for p in history] == [Decimal("1"), Decimal("2")]
