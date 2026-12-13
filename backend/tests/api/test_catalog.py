"""API tests for GET /api/v1/models (searchModels, #74)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.catalog import service as catalog
from app.core.db import Base
from app.pricing import service as pricing


@pytest.fixture
def seeded_client(client: TestClient, db_session: Session) -> TestClient:
    Base.metadata.create_all(db_session.get_bind())
    ids = catalog.add_models(
        db_session,
        [
            catalog.NewModel(
                name="Nissan Skyline GT-R (R34) V-Spec Lightning Yellow",
                brand="MiniGT",
                scale="1:64",
                series=None,
                search_keyword="mini gt skyline r34 (762,mgt00762)",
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
    pricing.save_seed_prices(
        db_session,
        [
            pricing.SeedPrice(
                model_id=ids["mini gt skyline r34 (762,mgt00762)"],
                price_try=Decimal("850.00"),
                price_date=date(2026, 11, 21),
            ),
        ],
    )
    db_session.commit()
    return client


@pytest.mark.api
def test_search_models_public_and_sorted(seeded_client: TestClient) -> None:
    response = seeded_client.get("/api/v1/models")
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 3
    assert [m["brand"] for m in body] == ["Hot Wheels", "Hot Wheels", "MiniGT"]
    assert body[2]["currentPrice"] == 850.0
    assert body[1]["currentPrice"] is None


@pytest.mark.api
def test_search_models_filters_by_query_and_brand(seeded_client: TestClient) -> None:
    response = seeded_client.get("/api/v1/models", params={"q": "skyline", "brand": "MiniGT"})
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["brand"] == "MiniGT"
    assert "Skyline" in body[0]["name"]


@pytest.mark.api
def test_search_models_rejects_limit_above_50(seeded_client: TestClient) -> None:
    response = seeded_client.get("/api/v1/models", params={"limit": 51})
    assert response.status_code == 400
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "VALIDATION_ERROR"
