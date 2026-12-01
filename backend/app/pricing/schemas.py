"""Response models of the pricing module, named as in api/openapi.yaml."""

import datetime as dt

from pydantic import BaseModel


class PricePoint(BaseModel):
    date: dt.date
    price: float  # TRY; a JSON number, as in the contract
