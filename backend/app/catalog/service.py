"""Business logic of the catalog module."""

from collections.abc import Iterable
from dataclasses import dataclass

from sqlalchemy import func, or_, select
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
    """Return one catalogue model by id, or None when it does not exist."""
    return db.get(DiecastModel, model_id)


def search_models(
    db: Session,
    *,
    q: str | None = None,
    brand: str | None = None,
    scale: str | None = None,
    series: str | None = None,
    limit: int = 20,
    offset: int = 0,
) -> list[DiecastModel]:
    """Search catalogue models ordered by brand and name, paged by limit and offset."""
    stmt = select(DiecastModel)

    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(
            or_(
                DiecastModel.name.ilike(pattern),
                DiecastModel.brand.ilike(pattern),
                DiecastModel.series.ilike(pattern),
            )
        )
    if brand and brand.strip():
        stmt = stmt.where(func.lower(DiecastModel.brand) == brand.strip().lower())
    if scale and scale.strip():
        stmt = stmt.where(func.lower(DiecastModel.scale) == scale.strip().lower())
    if series and series.strip():
        stmt = stmt.where(func.lower(DiecastModel.series) == series.strip().lower())

    stmt = (
        stmt.order_by(DiecastModel.brand.asc(), DiecastModel.name.asc(), DiecastModel.id.asc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt))


def list_search_keywords(db: Session) -> list[tuple[int, str]]:
    """(id, search_keyword) of every catalogue model, for the daily price job."""
    rows = db.execute(
        select(DiecastModel.id, DiecastModel.search_keyword).order_by(DiecastModel.id)
    )
    return [(row.id, row.search_keyword) for row in rows]
