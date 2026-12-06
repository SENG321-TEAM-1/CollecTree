"""Request and response schemas of the collection module (api/openapi.yaml)."""

from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.catalog.schemas import DiecastModelOut


class NewCollectionItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    modelId: int = Field(gt=0)  # noqa: N815 (name from api/openapi.yaml)
    purchasePrice: Decimal = Field(  # noqa: N815
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    purchaseDate: date  # noqa: N815
    openForTrade: bool = False  # noqa: N815

    @field_validator("purchaseDate")
    @classmethod
    def purchase_date_not_in_future(cls, value: date) -> date:
        if value > datetime.now(ZoneInfo("Europe/Istanbul")).date():
            raise ValueError("Purchase date cannot be in the future.")
        return value


class CollectionItemOut(BaseModel):
    id: int
    owner: str
    model: DiecastModelOut
    openForTrade: bool  # noqa: N815
    purchasePrice: float | None = None  # noqa: N815
    purchaseDate: date | None = None  # noqa: N815
