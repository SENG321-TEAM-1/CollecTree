"""Response models of the pricing module, named as in api/openapi.yaml."""

import datetime as dt

from pydantic import BaseModel


class PricePoint(BaseModel):
    date: dt.date
    price: float  # TRY; a JSON number, as in the contract


class Portfolio(BaseModel):
    itemCount: int  # noqa: N815
    totalPurchasePrice: float  # noqa: N815  (TRY; a JSON number, as in the contract)
    totalCurrentValue: float  # noqa: N815
    profitLoss: float  # noqa: N815


class PortfolioPoint(BaseModel):
    date: dt.date
    totalPurchasePrice: float  # noqa: N815
    totalCurrentValue: float  # noqa: N815
