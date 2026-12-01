"""Business logic of the catalog module."""

from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.catalog.models import DiecastModel


@dataclass(frozen=True)
class NewModel:
    name: str
    brand: str
    scale: str
    search_keyword: str
    series: str | None = None
    image_url: str | None = None


def count_models(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(DiecastModel)) or 0


def add_models(db: Session, models: Iterable[NewModel]) -> dict[str, int]:
    """Add catalogue models and return their ids by search keyword."""
    rows = [DiecastModel(**model.__dict__) for model in models]
    db.add_all(rows)
    db.flush()
    return {row.search_keyword: row.id for row in rows}


def get_model(db: Session, model_id: int) -> DiecastModel | None:
    return db.get(DiecastModel, model_id)


def list_search_keywords(db: Session) -> list[tuple[int, str]]:
    """(id, search_keyword) of every catalogue model, for the daily price job."""
    rows = db.execute(
        select(DiecastModel.id, DiecastModel.search_keyword).order_by(DiecastModel.id)
    )
    return [(row.id, row.search_keyword) for row in rows]
