"""Chooses the price source from PRICE_PROVIDER (.env.example)."""

from pathlib import Path

from app.core.config import Settings
from app.pricing.providers.base import PriceProvider
from app.pricing.providers.ebay import EbayPriceProvider
from app.pricing.providers.fixed import SeedPriceProvider


def get_price_provider(settings: Settings) -> PriceProvider:
    if settings.price_provider == "ebay":
        return EbayPriceProvider(
            settings.ebay_client_id, settings.ebay_client_secret, settings.ebay_environment
        )
    return SeedPriceProvider(Path(settings.seed_catalog_path))
