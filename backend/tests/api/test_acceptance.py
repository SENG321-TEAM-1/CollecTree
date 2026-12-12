"""Acceptance tests of the Sprint 3 stories that the endpoint tests do not cover yet
(US-02, US-03, US-06, US-10; #77, #79, #80, #83, #152)."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.core.security import create_access_token
from app.pricing import portfolio
from app.pricing.models import PriceSnapshot

pytestmark = pytest.mark.api


@pytest.fixture
def models(db_session: Session) -> dict[str, int]:
    rows = {
        "skyline": DiecastModel(
            name="Skyline R34", brand="MiniGT", scale="1:64", search_keyword="r34"
        ),
        "datsun": DiecastModel(
            name="Datsun 510 Wagon",
            brand="Hot Wheels",
            scale="1:64",
            series="Car Culture",
            search_keyword="datsun",
        ),
        "enzo": DiecastModel(name="Enzo", brand="Hot Wheels", scale="1:18", search_keyword="enzo"),
    }
    db_session.add_all(rows.values())
    db_session.flush()
    db_session.add(
        PriceSnapshot(
            model_id=rows["skyline"].id,
            price_date=date(2026, 12, 1),
            price_try=Decimal("600.00"),
            source="seed",
        )
    )
    db_session.commit()
    return {name: row.id for name, row in rows.items()}


def _add(client: TestClient, headers: dict[str, str], model_id: int, price: float) -> dict:
    response = client.post(
        "/api/v1/items",
        headers=headers,
        json={"modelId": model_id, "purchasePrice": price, "purchaseDate": "2026-11-20"},
    )
    assert response.status_code == 201
    return response.json()


def _portfolio(client: TestClient, headers: dict[str, str]) -> dict:
    response = client.get("/api/v1/me/portfolio", headers=headers)
    assert response.status_code == 200
    return response.json()


# US-02 (#80)


@pytest.mark.parametrize(
    ("params", "names"),
    [
        ({"scale": "1:18"}, ["Enzo"]),
        ({"series": "car culture"}, ["Datsun 510 Wagon"]),
        ({"brand": "hot wheels", "scale": "1:64"}, ["Datsun 510 Wagon"]),
    ],
    ids=["scale", "series", "brand and scale"],
)
def test_us02_the_catalogue_is_filtered_by_scale_and_series(
    client: TestClient, models: dict[str, int], params: dict[str, str], names: list[str]
) -> None:
    response = client.get("/api/v1/models", params=params)

    assert response.status_code == 200
    assert [model["name"] for model in response.json()] == names


@pytest.mark.parametrize(
    "body",
    [
        {"purchaseDate": "2026-11-20"},
        {"purchasePrice": 100},
        {"purchasePrice": 100, "purchaseDate": "2026-11-20", "currentPrice": 999},
    ],
    ids=["no price", "no date", "market value sent"],
)
def test_us02_price_and_date_are_required_and_the_market_value_is_not_entered(
    client: TestClient, auth_headers: dict[str, str], models: dict[str, int], body: dict
) -> None:
    response = client.post(
        "/api/v1/items", headers=auth_headers, json={"modelId": models["skyline"], **body}
    )

    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_us02_the_market_value_is_filled_by_the_system(
    client: TestClient, auth_headers: dict[str, str], models: dict[str, int]
) -> None:
    priced = _add(client, auth_headers, models["skyline"], 450)
    unpriced = _add(client, auth_headers, models["enzo"], 4200)

    assert priced["model"]["currentPrice"] == 600.0
    assert unpriced["model"]["currentPrice"] is None


# US-03 (#83)


def test_us03_adding_an_item_updates_the_totals(
    client: TestClient, auth_headers: dict[str, str], models: dict[str, int]
) -> None:
    assert _portfolio(client, auth_headers)["itemCount"] == 0

    _add(client, auth_headers, models["skyline"], 450)

    assert _portfolio(client, auth_headers) == {
        "itemCount": 1,
        "totalPurchasePrice": 450.0,
        "totalCurrentValue": 600.0,
        "profitLoss": 150.0,
    }


def test_us03_a_new_daily_price_updates_the_totals(
    client: TestClient,
    auth_headers: dict[str, str],
    models: dict[str, int],
    db_session: Session,
) -> None:
    _add(client, auth_headers, models["skyline"], 450)
    db_session.add(
        PriceSnapshot(
            model_id=models["skyline"],
            price_date=portfolio.today(),
            price_try=Decimal("700.00"),
            source="ebay",
        )
    )
    db_session.commit()

    body = _portfolio(client, auth_headers)

    assert body["totalCurrentValue"] == 700.0
    assert body["profitLoss"] == 250.0


def test_us03_the_portfolio_of_another_user_is_not_shown(
    client: TestClient, auth_headers: dict[str, str], models: dict[str, int], db_session: Session
) -> None:
    _add(client, auth_headers, models["skyline"], 450)
    other = User(username="other", email="other@example.com", password_hash="x")
    db_session.add(other)
    db_session.commit()

    body = _portfolio(client, {"Authorization": f"Bearer {create_access_token(other.id)}"})

    assert body["itemCount"] == 0


# US-10 (#152)


def test_us10_a_price_change_updates_the_totals(
    client: TestClient, auth_headers: dict[str, str], models: dict[str, int]
) -> None:
    item = _add(client, auth_headers, models["skyline"], 450)

    response = client.patch(
        f"/api/v1/items/{item['id']}", headers=auth_headers, json={"purchasePrice": 500}
    )

    assert response.status_code == 200
    body = _portfolio(client, auth_headers)
    assert body["totalPurchasePrice"] == 500.0
    assert body["profitLoss"] == 100.0


# US-06 (#79): pages that need a login refuse a missing, wrong, or expired token


@pytest.mark.parametrize(
    "token",
    ["not-a-token", "expired"],
    ids=["tampered token", "expired token"],
)
@pytest.mark.parametrize(
    ("method", "path"),
    [("post", "/api/v1/items"), ("get", "/api/v1/me/portfolio"), ("patch", "/api/v1/items/1")],
)
def test_us06_a_wrong_or_expired_token_returns_401(
    client: TestClient, user: User, token: str, method: str, path: str
) -> None:
    if token == "expired":
        token = create_access_token(user.id, now=datetime.now(UTC) - timedelta(days=30))

    response = client.request(
        method, path, headers={"Authorization": f"Bearer {token}"}, json={"purchasePrice": 1}
    )

    assert response.status_code == 401
    assert response.headers["content-type"].startswith("application/problem+json")
