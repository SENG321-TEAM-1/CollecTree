"""The daily price job (sequence diagram 3 in docs/architecture/uml-diagrams.md).

Prices every catalogue model once a day. A failing model never stops the job (NFR-REL-01)
and a missing rate never stops it either (NFR-REL-02). Run it once by hand with
`python -m app.pricing.job`.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.catalog import service as catalog
from app.core.config import get_settings
from app.core.db import get_session_factory
from app.pricing import service
from app.pricing.providers import PriceProvider, RateProvider, get_price_provider
from app.pricing.providers.tcmb import TcmbRateProvider

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class JobSummary:
    updated: int
    kept: int
    failed: int


def today() -> date:
    settings = get_settings()
    return datetime.now(ZoneInfo(settings.price_job_timezone)).date()


def run_price_job(
    session_factory: Callable[[], Session],
    prices: PriceProvider,
    rates: RateProvider,
    day: date,
) -> JobSummary:
    """Update the price of every model for `day`; each model is saved on its own."""
    with session_factory() as db, db.begin():
        rate = service.rate_for_day(db, day, rates)
        rate_date = rate.rate_date if rate else None
        models = catalog.list_search_keywords(db)

    updated = kept = failed = 0
    for model_id, keyword in models:
        try:
            with session_factory() as db, db.begin():
                rate = service.get_rate(db, rate_date) if rate_date else None
                if service.update_model_price(db, model_id, keyword, prices, rate, day):
                    updated += 1
                else:
                    kept += 1
        except Exception:
            log.exception("Price job: model %s failed; its last price is kept", model_id)
            failed += 1

    summary = JobSummary(updated=updated, kept=kept, failed=failed)
    log.info("Price job for %s: %d updated, %d kept, %d failed", day, updated, kept, failed)
    return summary


def run_once() -> JobSummary:
    """Run the job with the configured sources (used by the scheduler and by hand)."""
    settings = get_settings()
    return run_price_job(
        get_session_factory(),
        get_price_provider(settings),
        TcmbRateProvider(settings.tcmb_rates_url),
        today(),
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)  # one line per request is too much
    run_once()
