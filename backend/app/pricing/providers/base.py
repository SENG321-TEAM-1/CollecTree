"""The interfaces every price and exchange rate source implements."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal, Protocol

Currency = Literal["USD", "TRY"]
Source = Literal["ebay", "seed", "mock"]


class ProviderError(Exception):
    """The source could not be reached or answered with an error. The last price is kept."""


@dataclass(frozen=True)
class PriceQuote:
    """One accepted market price of a model.

    eBay prices are in USD and are converted to TRY with the daily rate; seed prices are
    already in TRY. `sample_size` is the number of listings in the median (None for seed).
    """

    amount: Decimal
    currency: Currency
    source: Source
    sample_size: int | None = None


class PriceProvider(Protocol):
    def quote(self, search_keyword: str) -> PriceQuote | None:
        """Return today's price for the release named by `search_keyword`.

        Return None when the source answered but gave no acceptable price (too few listings
        or an inconsistent result); raise ProviderError when the source failed. In both cases
        the caller keeps the last known price.
        """
        ...


@dataclass(frozen=True)
class Rate:
    """The USD to TRY rate and the day the central bank published it."""

    published_on: date
    usd_to_try: Decimal


class RateProvider(Protocol):
    def latest(self) -> Rate:
        """Return the latest published rate, or raise ProviderError."""
        ...
