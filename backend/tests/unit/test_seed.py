"""The seed loader against a small CSV file and an in-memory SQLite database."""

from collections.abc import Iterator
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.catalog.models import DiecastModel
from app.core.db import Base
from app.pricing.models import PriceSnapshot
from app.seed import load_seed, read_catalog

pytestmark = pytest.mark.unit

HEADER = "brand,name,scale,series,image_url,search_keyword,price_try,price_source,price_date\n"


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def _csv(tmp_path: Path, body: str, header: str = HEADER) -> Path:
    path = tmp_path / "catalog.csv"
    path.write_text(header + body, encoding="utf-8")
    return path


def test_models_and_prices_are_loaded(db: Session, tmp_path: Path) -> None:
    path = _csv(
        tmp_path,
        'MiniGT,Skyline R34,1:64,,,"mini gt r34 (762)",850.00,manual,2026-11-21\n'
        "Hot Wheels,Civic,1:64,Mainline, ,hw civic,,,\n",
    )

    result = load_seed(db, path)

    assert (result.models, result.prices) == (2, 1)
    r34 = db.scalars(select(DiecastModel).where(DiecastModel.brand == "MiniGT")).one()
    assert (r34.series, r34.image_url) == (None, None)
    civic = db.scalars(select(DiecastModel).where(DiecastModel.brand == "Hot Wheels")).one()
    assert (civic.series, civic.image_url) == ("Mainline", None)
    price = db.scalars(select(PriceSnapshot)).one()
    assert price.model_id == r34.id
    assert price.price_try == Decimal("850.00")
    assert price.price_date == date(2026, 11, 21)
    assert price.source == "seed"
    assert price.price_usd is None


def test_nothing_is_loaded_when_the_catalogue_has_models(db: Session, tmp_path: Path) -> None:
    db.add(DiecastModel(name="Existing", brand="MiniGT", scale="1:64", search_keyword="x"))
    db.flush()
    path = _csv(tmp_path, "MiniGT,R34,1:64,,,r34,850,manual,2026-11-21\n")

    result = load_seed(db, path)

    assert (result.models, result.prices) == (0, 0)


def test_file_without_required_columns_is_refused(tmp_path: Path) -> None:
    path = _csv(tmp_path, "MiniGT,R34\n", header="brand,name\n")

    with pytest.raises(ValueError, match="scale, search_keyword"):
        read_catalog(path)


def test_repository_seed_file_is_valid() -> None:
    from app.core.config import get_settings

    rows = read_catalog(Path(get_settings().seed_catalog_path))

    assert len(rows) >= 30
    keywords = [row["search_keyword"] for row in rows]
    assert len(keywords) == len(set(keywords)), "search keywords must be unique"


def test_main_loads_the_file_from_the_settings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    import app.seed as seed
    from app.core.config import Settings

    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    path = _csv(tmp_path, "MiniGT,R34,1:64,,,r34,850,manual,2026-11-21\n")
    monkeypatch.setattr(seed, "get_settings", lambda: Settings(seed_catalog_path=str(path)))
    monkeypatch.setattr(seed, "get_session_factory", lambda: lambda: Session(engine))
    caplog.set_level("INFO")

    seed.main()
    seed.main()

    assert "Seed loaded: 1 models, 1 prices" in caplog.text
    assert "seed data skipped" in caplog.text
    with Session(engine) as db:
        assert len(db.scalars(select(DiecastModel)).all()) == 1
