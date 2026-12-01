"""TcmbRateProvider: the daily USD to TRY rate of the Central Bank (ADR-003, decision 2)."""

import xml.etree.ElementTree as ET
from datetime import datetime
from decimal import Decimal, InvalidOperation

import httpx

from app.pricing.providers.base import ProviderError, Rate


class TcmbRateProvider:
    def __init__(self, url: str, http: httpx.Client | None = None) -> None:
        self._url = url
        self._http = http or httpx.Client(timeout=30)

    def latest(self) -> Rate:
        try:
            response = self._http.get(self._url)
            response.raise_for_status()
            return parse_rates(response.content)
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderError(f"TCMB rate not available: {exc}") from exc


def parse_rates(xml: bytes) -> Rate:
    """Read the USD `ForexSelling` rate and the publication date (`Date`, MM/DD/YYYY)."""
    try:
        root = ET.fromstring(xml)
        published_on = datetime.strptime(root.attrib["Date"], "%m/%d/%Y").date()
        usd = root.find("./Currency[@Kod='USD']")
        if usd is None:
            raise ValueError("no USD rate in the TCMB file")
        rate = Decimal((usd.findtext("ForexSelling") or "").strip())
    except (ET.ParseError, KeyError, InvalidOperation) as exc:
        raise ValueError(f"unexpected TCMB file: {exc}") from exc
    if rate <= 0:
        raise ValueError("the USD rate is not positive")
    return Rate(published_on=published_on, usd_to_try=rate)
