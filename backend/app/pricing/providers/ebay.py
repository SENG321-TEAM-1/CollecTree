"""EbayPriceProvider: the median new-in-box asking price on eBay US (ADR-003, decision 1).

Nothing returned by eBay is stored: only the median and the number of listings it came from
(ADR-003, decision 4).
"""

import time
from decimal import Decimal, InvalidOperation

import httpx

from app.pricing.providers.base import PriceQuote, ProviderError
from app.pricing.providers.matching import consistent_median, parse_keyword, title_matches

HOSTS = {"sandbox": "https://api.sandbox.ebay.com", "production": "https://api.ebay.com"}
SCOPE = "https://api.ebay.com/oauth/api_scope"
MARKETPLACE = "EBAY_US"
DIECAST_CATEGORY = "222"
FILTER = "conditionIds:{1000},buyingOptions:{FIXED_PRICE}"
LISTINGS_PER_MODEL = 100


class EbayPriceProvider:
    def __init__(
        self,
        client_id: str,
        client_secret: str,
        environment: str = "production",
        http: httpx.Client | None = None,
    ) -> None:
        if not client_id or not client_secret:
            raise ValueError("EBAY_CLIENT_ID and EBAY_CLIENT_SECRET are needed for eBay prices")
        self._host = HOSTS[environment]
        self._auth = (client_id, client_secret)
        self._http = http or httpx.Client(timeout=30)
        self._token: str | None = None
        self._token_expires_at = 0.0

    def _access_token(self) -> str:
        """An application token (OAuth client credentials), renewed a minute before it expires."""
        if self._token and time.monotonic() < self._token_expires_at:
            return self._token
        response = self._request(
            "POST",
            f"{self._host}/identity/v1/oauth2/token",
            data={"grant_type": "client_credentials", "scope": SCOPE},
            auth=self._auth,
        )
        body = response.json()
        self._token = body["access_token"]
        self._token_expires_at = time.monotonic() + int(body.get("expires_in", 7200)) - 60
        return self._token

    def _request(self, method: str, url: str, **kwargs: object) -> httpx.Response:
        try:
            response = self._http.request(method, url, **kwargs)  # type: ignore[arg-type]
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise ProviderError(f"eBay request failed: {exc}") from exc
        return response

    def quote(self, search_keyword: str) -> PriceQuote | None:
        keyword = parse_keyword(search_keyword)
        response = self._request(
            "GET",
            f"{self._host}/buy/browse/v1/item_summary/search",
            params={
                "q": keyword.query,
                "category_ids": DIECAST_CATEGORY,
                "filter": FILTER,
                "limit": LISTINGS_PER_MODEL,
            },
            headers={
                "Authorization": f"Bearer {self._access_token()}",
                "X-EBAY-C-MARKETPLACE-ID": MARKETPLACE,
            },
        )
        prices = []
        for item in response.json().get("itemSummaries", []):
            price = item.get("price", {})
            if price.get("currency") != "USD" or not title_matches(item.get("title", ""), keyword):
                continue
            try:
                prices.append(Decimal(price["value"]))
            except (KeyError, InvalidOperation):
                continue
        median = consistent_median(prices)
        if median is None:
            return None
        return PriceQuote(amount=median, currency="USD", source="ebay", sample_size=len(prices))
