from pathlib import Path

import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.catalog.models import DiecastModel
from app.core.config import get_settings
from app.pricing.models import PriceSnapshot
from app.seed import load_seed

pytestmark = pytest.mark.db


def _count(db: Session, model: type) -> int:
    return db.scalar(select(func.count()).select_from(model))


def test_seed_file_loads_and_is_not_loaded_twice(migrated_db: Engine) -> None:
    path = Path(get_settings().seed_catalog_path)

    with Session(migrated_db) as db, db.begin():
        first = load_seed(db, path)
    with Session(migrated_db) as db, db.begin():
        second = load_seed(db, path)

    assert first.models > 0
    assert second.models == 0
    with Session(migrated_db) as db:
        assert _count(db, DiecastModel) == first.models
        assert _count(db, PriceSnapshot) == first.prices
        assert set(db.scalars(select(PriceSnapshot.source))) == {"seed"}
