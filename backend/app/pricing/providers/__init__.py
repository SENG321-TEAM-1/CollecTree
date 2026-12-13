"""Price and exchange rate sources of the pricing module (ADR-003; C4 model, section 3.1).

Other code uses only `PriceProvider`, `RateProvider` and `get_price_provider()`, so the source
can change without changes elsewhere.
"""

from app.pricing.providers.base import (
    PriceProvider,
    PriceQuote,
    ProviderError,
    Rate,
    RateProvider,
)
from app.pricing.providers.factory import get_price_provider

__all__ = [
    "PriceProvider",
    "PriceQuote",
    "ProviderError",
    "Rate",
    "RateProvider",
    "get_price_provider",
]
