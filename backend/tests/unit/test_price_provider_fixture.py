"""Smoke test for the price_provider fixture."""

from decimal import Decimal

import pytest

from app.pricing.providers import PriceQuote

pytestmark = pytest.mark.unit


def test_price_provider_returns_only_the_quotes_a_test_adds(price_provider):
    price_provider.prices["mini gt skyline r34"] = PriceQuote(
        amount=Decimal("850.00"), currency="TRY", source="mock"
    )

    assert price_provider.quote("mini gt skyline r34").amount == Decimal("850.00")
    assert price_provider.quote("unknown model") is None
