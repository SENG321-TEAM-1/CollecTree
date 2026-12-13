"""Request and response schemas of the collection module (api/openapi.yaml)."""

from datetime import date, datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.catalog.schemas import DiecastModelOut


def _not_in_future(value: date) -> date:
    """Purchase dates are calendar days in Istanbul, the time zone of the users."""
    if value > datetime.now(ZoneInfo("Europe/Istanbul")).date():
        raise ValueError("Purchase date cannot be in the future.")
    return value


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
        return _not_in_future(value)


class UpdateCollectionItem(BaseModel):
    """The fields of an item that its owner may change; the model cannot change (BR-19)."""

    model_config = ConfigDict(extra="forbid")

    purchasePrice: Decimal | None = Field(  # noqa: N815
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2,
    )
    purchaseDate: date | None = None  # noqa: N815
    openForTrade: bool | None = None  # noqa: N815

    @field_validator("purchaseDate")
    @classmethod
    def purchase_date_not_in_future(cls, value: date | None) -> date | None:
        return _not_in_future(value) if value is not None else value

    @model_validator(mode="after")
    def at_least_one_field_and_no_nulls(self) -> "UpdateCollectionItem":
        if not self.model_fields_set:
            raise ValueError("Send at least one field to change.")
        empty = sorted(name for name in self.model_fields_set if getattr(self, name) is None)
        if empty:
            raise ValueError(f"These fields cannot be null: {', '.join(empty)}.")
        return self


class CollectionItemOut(BaseModel):
    id: int
    owner: str
    model: DiecastModelOut
    openForTrade: bool  # noqa: N815
    purchasePrice: float | None = None  # noqa: N815
    purchaseDate: date | None = None  # noqa: N815
