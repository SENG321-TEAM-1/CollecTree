"""The eBay, TCMB, seed and mock sources, with the network replaced by httpx.MockTransport."""

from collections.abc import Callable
from datetime import date
from decimal import Decimal
from pathlib import Path

import httpx
import pytest

from app.core.config import Settings
from app.pricing.providers import PriceQuote, ProviderError, Rate, get_price_provider
from app.pricing.providers.ebay import EbayPriceProvider
from app.pricing.providers.fixed import MockPriceProvider, MockRateProvider, SeedPriceProvider
from app.pricing.providers.tcmb import TcmbRateProvider, parse_rates

pytestmark = pytest.mark.unit

KEYWORD = "mini gt skyline r34 (762,mgt00762)"


def _listing(title: str, value: str, currency: str = "USD") -> dict[str, object]:
    return {"title": title, "price": {"value": value, "currency": currency}}


GOOD = [_listing(f"Mini GT Skyline R34 MGT00762 #{i}", str(10 + i)) for i in range(5)]


def _ebay(
    listings: list[dict[str, object]] | None = None,
    search_status: int = 200,
    calls: list[httpx.Request] | None = None,
) -> EbayPriceProvider:
    def handler(request: httpx.Request) -> httpx.Response:
        if calls is not None:
            calls.append(request)
        if request.url.path == "/identity/v1/oauth2/token":
            return httpx.Response(200, json={"access_token": "token-1", "expires_in": 7200})
        if search_status != 200:
            return httpx.Response(search_status, json={"errors": []})
        return httpx.Response(200, json={"itemSummaries": GOOD if listings is None else listings})

    client = httpx.Client(transport=httpx.MockTransport(handler))
    return EbayPriceProvider("id", "secret", "production", http=client)


def test_ebay_quote_is_the_median_of_the_matching_listings() -> None:
    quote = _ebay().quote(KEYWORD)

    assert quote == PriceQuote(Decimal("12.00"), "USD", "ebay", sample_size=5)


def test_ebay_search_uses_the_adr_003_filters_and_the_token() -> None:
    calls: list[httpx.Request] = []

    _ebay(calls=calls).quote(KEYWORD)

    token, search = calls
    assert token.method == "POST"
    assert token.headers["authorization"].startswith("Basic ")
    params = search.url.params
    assert params["q"] == "mini gt skyline r34 (762,mgt00762)"
    assert params["category_ids"] == "222"
    assert params["filter"] == "conditionIds:{1000},buyingOptions:{FIXED_PRICE}"
    assert params["limit"] == "100"
    assert search.headers["authorization"] == "Bearer token-1"
    assert search.headers["x-ebay-c-marketplace-id"] == "EBAY_US"


def test_ebay_token_is_reused_until_it_expires() -> None:
    calls: list[httpx.Request] = []
    provider = _ebay(calls=calls)

    provider.quote(KEYWORD)
    provider.quote(KEYWORD)

    assert [c.url.path for c in calls].count("/identity/v1/oauth2/token") == 1


def test_ebay_ignores_other_currencies_other_models_and_bad_prices() -> None:
    listings = [
        *GOOD,
        _listing("Mini GT Skyline R34 MGT00762", "999", currency="EUR"),
        _listing("Mini GT Skyline R33 MGT00100", "999"),
        _listing("Mini GT Skyline R34 MGT00762", "not a number"),
        {"title": "Mini GT Skyline R34 MGT00762"},
    ]

    assert _ebay(listings).quote(KEYWORD) == PriceQuote(Decimal("12.00"), "USD", "ebay", 5)


def test_ebay_gives_no_price_when_too_few_listings_match() -> None:
    assert _ebay(GOOD[:4]).quote(KEYWORD) is None


def test_ebay_error_raises_provider_error() -> None:
    with pytest.raises(ProviderError):
        _ebay(search_status=500).quote(KEYWORD)


def test_ebay_needs_keys() -> None:
    with pytest.raises(ValueError, match="EBAY_CLIENT_ID"):
        EbayPriceProvider("", "", "production")


TCMB_XML = b"""<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="01.12.2026" Date="12/01/2026" Bulten_No="2026/229">
  <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD">
    <Unit>1</Unit><Isim>ABD DOLARI</Isim><CurrencyName>US DOLLAR</CurrencyName>
    <ForexBuying>42.4361</ForexBuying><ForexSelling>42.5126</ForexSelling>
  </Currency>
</Tarih_Date>"""


def test_tcmb_file_gives_the_usd_selling_rate_and_its_date() -> None:
    assert parse_rates(TCMB_XML) == Rate(date(2026, 12, 1), Decimal("42.5126"))


@pytest.mark.parametrize(
    "xml",
    [
        b"not xml",
        b'<Tarih_Date Date="12/01/2026"></Tarih_Date>',
        b'<Tarih_Date><Currency Kod="USD"><ForexSelling>1</ForexSelling></Currency></Tarih_Date>',
        TCMB_XML.replace(b"42.5126", b""),
        TCMB_XML.replace(b"42.5126", b"0"),
    ],
)
def test_unexpected_tcmb_file_is_refused(xml: bytes) -> None:
    with pytest.raises(ValueError):
        parse_rates(xml)


def _tcmb(handler: Callable[[httpx.Request], httpx.Response]) -> TcmbRateProvider:
    return TcmbRateProvider(
        "https://tcmb.test/today.xml", httpx.Client(transport=httpx.MockTransport(handler))
    )


def test_tcmb_provider_reads_the_rate() -> None:
    provider = _tcmb(lambda _: httpx.Response(200, content=TCMB_XML))

    assert provider.latest().usd_to_try == Decimal("42.5126")


@pytest.mark.parametrize(
    "response",
    [httpx.Response(503), httpx.Response(200, content=b"<html>maintenance</html>")],
)
def test_tcmb_failure_raises_provider_error(response: httpx.Response) -> None:
    with pytest.raises(ProviderError):
        _tcmb(lambda _: response).latest()


def test_seed_provider_returns_the_try_price_of_the_keyword(tmp_path: Path) -> None:
    path = tmp_path / "catalog.csv"
    path.write_text("search_keyword,price_try\nr34,850.00\ncivic,\n", encoding="utf-8")
    provider = SeedPriceProvider(path)

    assert provider.quote("r34") == PriceQuote(Decimal("850.00"), "TRY", "seed")
    assert provider.quote("civic") is None
    assert provider.quote("unknown") is None


def test_mock_providers_return_what_they_are_given() -> None:
    quote = PriceQuote(Decimal("10"), "USD", "mock", 5)
    prices = MockPriceProvider({"a": quote, "b": ProviderError("down")})

    assert prices.quote("a") == quote
    assert prices.quote("none") is None
    with pytest.raises(ProviderError):
        prices.quote("b")
    assert prices.calls == ["a", "none", "b"]
    with pytest.raises(ProviderError):
        MockRateProvider(None).latest()


def test_factory_uses_the_seed_file_by_default() -> None:
    assert isinstance(get_price_provider(Settings(_env_file=None)), SeedPriceProvider)


def test_factory_uses_ebay_when_configured() -> None:
    settings = Settings(
        _env_file=None, price_provider="ebay", ebay_client_id="id", ebay_client_secret="s"
    )

    assert isinstance(get_price_provider(settings), EbayPriceProvider)


def test_seed_file_of_the_repository_has_prices() -> None:
    provider = SeedPriceProvider(Path(Settings(_env_file=None).seed_catalog_path))

    assert provider.quote("mini gt skyline r34 (762,mgt00762)") is not None
