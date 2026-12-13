"""Loads the seed catalogue (data/seed/catalog.csv) when the catalogue is empty.

The backend container runs this after `alembic upgrade head` and before uvicorn (#114), so
restarting the system never duplicates data. Run it by hand with `python -m app.seed`.
"""

import csv
import logging
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from sqlalchemy.orm import Session

from app.catalog import service as catalog
from app.core.config import get_settings
from app.core.db import get_session_factory
from app.pricing import service as pricing

log = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"brand", "name", "scale", "search_keyword"}


@dataclass(frozen=True)
class SeedResult:
    models: int
    prices: int


def _optional(value: str | None) -> str | None:
    value = (value or "").strip()
    return value or None


def read_catalog(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path} is missing the columns: {', '.join(sorted(missing))}")
        return list(reader)


def load_seed(db: Session, path: Path) -> SeedResult:
    """Add the models and their seed prices, unless the catalogue already has models."""
    if catalog.count_models(db) > 0:
        return SeedResult(models=0, prices=0)

    rows = read_catalog(path)
    ids = catalog.add_models(
        db,
        (
            catalog.NewModel(
                name=row["name"].strip(),
                brand=row["brand"].strip(),
                scale=row["scale"].strip(),
                search_keyword=row["search_keyword"].strip(),
                series=_optional(row.get("series")),
                image_url=_optional(row.get("image_url")),
            )
            for row in rows
        ),
    )
    prices = pricing.save_seed_prices(
        db,
        (
            pricing.SeedPrice(
                model_id=ids[row["search_keyword"].strip()],
                price_try=Decimal(row["price_try"]),
                price_date=date.fromisoformat(row["price_date"]),
            )
            for row in rows
            if _optional(row.get("price_try")) and _optional(row.get("price_date"))
        ),
    )
    return SeedResult(models=len(ids), prices=prices)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    path = Path(get_settings().seed_catalog_path)
    with get_session_factory()() as db, db.begin():
        result = load_seed(db, path)
    if result.models:
        log.info("Seed loaded: %d models, %d prices from %s", result.models, result.prices, path)
    else:
        log.info("Catalogue is not empty; seed data skipped")


if __name__ == "__main__":
    main()
