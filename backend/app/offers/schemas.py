"""Request and response schemas of the offers module (api/openapi.yaml)."""

from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

PositiveItemId = Annotated[int, Field(gt=0)]
OfferAction = Literal["ACCEPTED", "REJECTED", "WITHDRAWN"]


class NewOffer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    targetItemId: int = Field(gt=0)  # noqa: N815 (name from api/openapi.yaml)
    offeredItemIds: list[PositiveItemId] | None = None  # noqa: N815
    cashAmount: Decimal | None = Field(  # noqa: N815
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )


class UpdateOfferStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: OfferAction


class OfferOut(BaseModel):
    id: int
    sender: str
    receiver: str
    targetItemId: int  # noqa: N815 (name from api/openapi.yaml)
    offeredItemIds: list[int]  # noqa: N815
    cashAmount: float  # noqa: N815
    status: str
    createdAt: datetime  # noqa: N815
