"""API tests of GET /models/{modelId}/prices (US-08, #55)."""

from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.catalog.models import DiecastModel
from app.pricing.models import PriceSnapshot

pytestmark = pytest.mark.api


@pytest.fixture
def model_id(db_session: Session) -> int:
    model = DiecastModel(name="R34", brand="MiniGT", scale="1:64", search_keyword="r34")
    db_session.add(model)
    db_session.flush()
    for day, price in [("2026-12-01", "667.25"), ("2026-11-21", "850.00"), ("2026-11-30", "700")]:
        db_session.add(
            PriceSnapshot(
                model_id=model.id,
                price_date=date.fromisoformat(day),
                price_try=price,
                source="seed",
            )
        )
    db_session.flush()
    return model.id


def test_history_is_in_try_from_oldest_to_newest(client: TestClient, model_id: int) -> None:
    response = client.get(f"/api/v1/models/{model_id}/prices")

    assert response.status_code == 200
    assert response.json() == [
        {"date": "2026-11-21", "price": 850.0},
        {"date": "2026-11-30", "price": 700.0},
        {"date": "2026-12-01", "price": 667.25},
    ]


def test_model_without_prices_has_an_empty_history(client: TestClient, db_session: Session) -> None:
    model = DiecastModel(name="New", brand="MiniGT", scale="1:64", search_keyword="new")
    db_session.add(model)
    db_session.flush()

    response = client.get(f"/api/v1/models/{model.id}/prices")

    assert (response.status_code, response.json()) == (200, [])


def test_unknown_model_returns_404(client: TestClient) -> None:
    response = client.get("/api/v1/models/999/prices")

    assert response.status_code == 404
    assert response.json()["code"] == "MODEL_NOT_FOUND"


def test_history_needs_no_token(client: TestClient, model_id: int) -> None:
    response = client.get(f"/api/v1/models/{model_id}/prices")

    assert response.status_code == 200


def test_non_numeric_model_id_returns_400(client: TestClient) -> None:
    assert client.get("/api/v1/models/abc/prices").status_code == 400
