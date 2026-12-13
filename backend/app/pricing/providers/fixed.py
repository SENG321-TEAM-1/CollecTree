"""Price sources that do not use the network: the seed file and a mock for tests."""

import csv
from decimal import Decimal
from pathlib import Path

from app.pricing.providers.base import PriceQuote, ProviderError, Rate


class SeedPriceProvider:
    """Hand-collected TRY prices from the seed catalogue (ADR-003, decision 3)."""

    def __init__(self, path: Path) -> None:
        self._prices: dict[str, Decimal] = {}
        with path.open(newline="", encoding="utf-8") as file:
            for row in csv.DictReader(file):
                value = (row.get("price_try") or "").strip()
                if value:
                    self._prices[row["search_keyword"].strip()] = Decimal(value)

    def quote(self, search_keyword: str) -> PriceQuote | None:
        price = self._prices.get(search_keyword)
        if price is None:
            return None
        return PriceQuote(amount=price, currency="TRY", source="seed")


class MockPriceProvider:
    """Fixed prices for tests. A keyword mapped to an exception raises it, to test failures."""

    def __init__(self, prices: dict[str, PriceQuote | Exception | None] | None = None) -> None:
        self.prices = dict(prices or {})
        self.calls: list[str] = []

    def quote(self, search_keyword: str) -> PriceQuote | None:
        self.calls.append(search_keyword)
        result = self.prices.get(search_keyword)
        if isinstance(result, Exception):
            raise result
        return result


class MockRateProvider:
    """A fixed exchange rate for tests; pass None to simulate an unreachable central bank."""

    def __init__(self, rate: Rate | None) -> None:
        self.rate = rate

    def latest(self) -> Rate:
        if self.rate is None:
            raise ProviderError("TCMB is not reachable")
        return self.rate
