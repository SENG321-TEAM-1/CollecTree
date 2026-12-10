"""Unit tests for the catalog and pricing latest-price service functions (#74)."""

from datetime import date
from decimal import Decimal

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401
from app.catalog import service as catalog
from app.core.db import Base
from app.pricing import service as pricing


@pytest.fixture
def db() -> Session:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def _seed_sample_models(db: Session) -> dict[str, int]:
    ids = catalog.add_models(
        db,
        [
            catalog.NewModel(
                name="Nissan Skyline GT-R (R34) V-Spec Lightning Yellow",
                brand="MiniGT",
                scale="1:64",
                series=None,
                search_keyword="mini gt skyline r34 (762,mgt00762)",
            ),
            catalog.NewModel(
                name="Porsche 911 (992) GT3 RS Weissach Package White",
                brand="MiniGT",
                scale="1:64",
                series=None,
                search_keyword="mini gt porsche gt3 rs (853,mgt00853)",
            ),
            catalog.NewModel(
                name="'71 Datsun Bluebird 510 Wagon",
                brand="Hot Wheels",
                scale="1:64",
                series="Car Culture Japan Historics",
                search_keyword="hot wheels japan historics datsun 510 wagon",
            ),
            catalog.NewModel(
                name="Ferrari Enzo Red",
                brand="Hot Wheels",
                scale="1:18",
                series=None,
                search_keyword="hot wheels 1:18 ferrari enzo red",
            ),
        ],
    )
    db.commit()
    return ids


@pytest.mark.unit
def test_search_models_orders_by_brand_and_name(db: Session) -> None:
    _seed_sample_models(db)
    results = catalog.search_models(db)
    assert [(m.brand, m.name) for m in results] == [
        ("Hot Wheels", "'71 Datsun Bluebird 510 Wagon"),
        ("Hot Wheels", "Ferrari Enzo Red"),
        ("MiniGT", "Nissan Skyline GT-R (R34) V-Spec Lightning Yellow"),
        ("MiniGT", "Porsche 911 (992) GT3 RS Weissach Package White"),
    ]


@pytest.mark.unit
def test_search_models_filters_by_q_case_insensitively(db: Session) -> None:
    _seed_sample_models(db)
    by_name = catalog.search_models(db, q="SKYLINE")
    assert len(by_name) == 1
    assert "Skyline" in by_name[0].name

    by_series = catalog.search_models(db, q="japan historics")
    assert len(by_series) == 1
    assert by_series[0].series == "Car Culture Japan Historics"

    by_brand = catalog.search_models(db, q="minigt")
    assert len(by_brand) == 2


@pytest.mark.unit
def test_search_models_filters_and_paginates(db: Session) -> None:
    _seed_sample_models(db)
    hw_118 = catalog.search_models(db, brand="hot wheels", scale="1:18")
    assert [m.name for m in hw_118] == ["Ferrari Enzo Red"]

    page = catalog.search_models(db, limit=2, offset=1)
    assert len(page) == 2
    assert page[0].name == "Ferrari Enzo Red"
    assert page[1].brand == "MiniGT"


@pytest.mark.unit
def test_get_model_and_latest_prices(db: Session) -> None:
    ids = _seed_sample_models(db)
    skyline_id = ids["mini gt skyline r34 (762,mgt00762)"]
    enzo_id = ids["hot wheels 1:18 ferrari enzo red"]

    assert catalog.get_model(db, skyline_id) is not None
    assert catalog.get_model(db, 999999) is None

    pricing.save_seed_prices(
        db,
        [
            pricing.SeedPrice(
                model_id=skyline_id, price_try=Decimal("600.00"), price_date=date(2026, 11, 10)
            ),
            pricing.SeedPrice(
                model_id=skyline_id, price_try=Decimal("668.06"), price_date=date(2026, 11, 21)
            ),
        ],
    )
    db.commit()

    assert pricing.latest_price(db, skyline_id) == Decimal("668.06")
    assert pricing.latest_price(db, enzo_id) is None
