"""Request and response schemas of the catalog module (api/openapi.yaml)."""

from pydantic import BaseModel


class DiecastModelOut(BaseModel):
    id: int
    name: str
    brand: str
    scale: str
    series: str | None = None
    currentPrice: float | None = None  # noqa: N815 (name from api/openapi.yaml)
