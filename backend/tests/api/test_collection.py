"""API tests for POST /api/v1/items (addItem, #74)."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog import service as catalog
from app.core.db import Base
from app.core.security import create_access_token, hash_password
from app.pricing import service as pricing


@pytest.fixture
def auth_setup(client: TestClient, db_session: Session) -> dict[str, object]:
    Base.metadata.create_all(db_session.get_bind())
    user = User(
        username="ata_minigt",
        email="ata@collectree.dev",
        password_hash=hash_password("password123"),
    )
    db_session.add(user)
    ids = catalog.add_models(
        db_session,
        [
            catalog.NewModel(
                name="Nissan Skyline GT-R (R34) V-Spec Lightning Yellow",
                brand="MiniGT",
                scale="1:64",
                search_keyword="mini gt skyline r34 (762,mgt00762)",
            ),
        ],
    )
    model_id = ids["mini gt skyline r34 (762,mgt00762)"]
    pricing.save_seed_prices(
        db_session,
        [
            pricing.SeedPrice(
                model_id=model_id,
                price_try=Decimal("850.00"),
                price_date=date(2026, 11, 21),
            ),
        ],
    )
    db_session.commit()
    token = create_access_token(user.id)
    return {"client": client, "model_id": model_id, "token": token, "username": user.username}


@pytest.mark.api
def test_add_item_returns_201(auth_setup: dict[str, object]) -> None:
    client: TestClient = auth_setup["client"]  # type: ignore[assignment]
    token: str = auth_setup["token"]  # type: ignore[assignment]
    model_id: int = auth_setup["model_id"]  # type: ignore[assignment]

    response = client.post(
        "/api/v1/items",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "modelId": model_id,
            "purchasePrice": 450.00,
            "purchaseDate": "2026-09-14",
            "openForTrade": True,
        },
    )

    assert response.status_code == 201
    body = response.json()
    assert body["owner"] == "ata_minigt"
    assert body["purchasePrice"] == 450.0
    assert body["purchaseDate"] == "2026-09-14"
    assert body["openForTrade"] is True
    assert body["model"]["id"] == model_id
    assert body["model"]["currentPrice"] == 850.0


@pytest.mark.api
def test_add_item_requires_token_401(auth_setup: dict[str, object]) -> None:
    client: TestClient = auth_setup["client"]  # type: ignore[assignment]
    model_id: int = auth_setup["model_id"]  # type: ignore[assignment]

    response = client.post(
        "/api/v1/items",
        json={
            "modelId": model_id,
            "purchasePrice": 450.00,
            "purchaseDate": "2026-09-14",
        },
    )
    assert response.status_code == 401
    assert response.headers["content-type"].startswith("application/problem+json")


@pytest.mark.api
def test_add_item_rejects_negative_price_and_future_date_400(auth_setup: dict[str, object]) -> None:
    client: TestClient = auth_setup["client"]  # type: ignore[assignment]
    token: str = auth_setup["token"]  # type: ignore[assignment]
    model_id: int = auth_setup["model_id"]  # type: ignore[assignment]
    tomorrow = (datetime.now(ZoneInfo("Europe/Istanbul")).date() + timedelta(days=1)).isoformat()

    neg = client.post(
        "/api/v1/items",
        headers={"Authorization": f"Bearer {token}"},
        json={"modelId": model_id, "purchasePrice": -10, "purchaseDate": "2026-09-14"},
    )
    assert neg.status_code == 400
    assert neg.json()["code"] == "VALIDATION_ERROR"

    future = client.post(
        "/api/v1/items",
        headers={"Authorization": f"Bearer {token}"},
        json={"modelId": model_id, "purchasePrice": 450.00, "purchaseDate": tomorrow},
    )
    assert future.status_code == 400
    assert future.json()["code"] == "VALIDATION_ERROR"
    assert "purchaseDate" in future.json()["detail"]


@pytest.mark.api
def test_add_item_unknown_model_returns_404(auth_setup: dict[str, object]) -> None:
    client: TestClient = auth_setup["client"]  # type: ignore[assignment]
    token: str = auth_setup["token"]  # type: ignore[assignment]

    response = client.post(
        "/api/v1/items",
        headers={"Authorization": f"Bearer {token}"},
        json={"modelId": 999999, "purchasePrice": 450.00, "purchaseDate": "2026-09-14"},
    )
    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "MODEL_NOT_FOUND"
