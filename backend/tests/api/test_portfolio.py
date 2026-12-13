"""API tests of GET /me/portfolio and GET /me/portfolio/history (US-03, #70)."""

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.security import create_access_token
from app.pricing import portfolio
from app.pricing.models import PriceSnapshot

pytestmark = pytest.mark.api


def _at(day: date) -> datetime:
    """Noon in Istanbul on `day`, stored in UTC."""
    return datetime(day.year, day.month, day.day, 9, 0, tzinfo=UTC)


@pytest.fixture
def setup(db_session: Session) -> dict[str, int]:
    """Elif owns a Skyline (priced) and an Enzo (no price yet) and removed a Supra; Ata owns
    an item too, which must never count for Elif."""
    elif_ = User(username="elif", email="elif@example.com", password_hash="x")
    ata = User(username="ata", email="ata@example.com", password_hash="x")
    skyline = DiecastModel(name="Skyline", brand="MiniGT", scale="1:64", search_keyword="r34")
    enzo = DiecastModel(name="Enzo", brand="Hot Wheels", scale="1:18", search_keyword="enzo")
    supra = DiecastModel(name="Supra", brand="Tarmac", scale="1:64", search_keyword="supra")
    db_session.add_all([elif_, ata, skyline, enzo, supra])
    db_session.flush()

    def item(owner: User, model: DiecastModel, price: str, added: date, removed=None):
        return CollectionItem(
            owner_id=owner.id,
            model_id=model.id,
            purchase_price=Decimal(price),
            purchase_date=added,
            added_at=_at(added),
            removed_at=_at(removed) if removed else None,
        )

    db_session.add_all(
        [
            item(elif_, skyline, "450.00", date(2026, 12, 1)),
            item(elif_, enzo, "4200.00", date(2026, 12, 3)),
            item(elif_, supra, "300.00", date(2026, 12, 1), removed=date(2026, 12, 4)),
            item(ata, skyline, "999.00", date(2026, 12, 1)),
            PriceSnapshot(
                model_id=skyline.id,
                price_date=date(2026, 12, 2),
                price_try=Decimal("500.00"),
                source="seed",
            ),
            PriceSnapshot(
                model_id=skyline.id,
                price_date=date(2026, 12, 4),
                price_try=Decimal("570.50"),
                source="ebay",
            ),
            PriceSnapshot(
                model_id=supra.id,
                price_date=date(2026, 12, 1),
                price_try=Decimal("320.00"),
                source="seed",
            ),
        ]
    )
    db_session.commit()
    return {"elif": elif_.id, "ata": ata.id}


def _get(client: TestClient, path: str, user_id: int | None, **params: str) -> object:
    headers = {"Authorization": f"Bearer {create_access_token(user_id)}"} if user_id else {}
    return client.get(f"/api/v1{path}", headers=headers, params=params)


def test_the_portfolio_totals_the_items_i_have_now(
    client: TestClient, setup: dict[str, int]
) -> None:
    response = _get(client, "/me/portfolio", setup["elif"])

    assert response.status_code == 200
    # The removed Supra does not count; the Enzo has no price, so it counts at 4200 (BR-14).
    assert response.json() == {
        "itemCount": 2,
        "totalPurchasePrice": 4650.0,
        "totalCurrentValue": 4770.5,
        "profitLoss": 120.5,
    }


def test_only_my_own_items_count(client: TestClient, setup: dict[str, int]) -> None:
    body = _get(client, "/me/portfolio", setup["ata"]).json()

    assert body == {
        "itemCount": 1,
        "totalPurchasePrice": 999.0,
        "totalCurrentValue": 570.5,
        "profitLoss": -428.5,
    }


def test_the_history_has_one_point_per_day(client: TestClient, setup: dict[str, int]) -> None:
    response = _get(
        client, "/me/portfolio/history", setup["elif"], **{"from": "2026-11-30", "to": "2026-12-05"}
    )

    assert response.status_code == 200
    points = [(p["date"], p["totalPurchasePrice"], p["totalCurrentValue"]) for p in response.json()]
    assert points == [
        ("2026-11-30", 0.0, 0.0),  # nothing owned yet
        ("2026-12-01", 750.0, 770.0),  # Skyline 450 (no price yet) + Supra 320
        ("2026-12-02", 750.0, 820.0),  # Skyline 500 + Supra 320
        ("2026-12-03", 4950.0, 5020.0),  # + Enzo at its purchase price
        ("2026-12-04", 4650.0, 4770.5),  # Supra removed; Skyline 570.50
        ("2026-12-05", 4650.0, 4770.5),  # the last price stays
    ]


def test_the_history_ends_today_and_covers_30_days_by_default(
    client: TestClient, setup: dict[str, int]
) -> None:
    points = _get(client, "/me/portfolio/history", setup["elif"]).json()

    assert len(points) == 31
    assert points[-1]["date"] == portfolio.today().isoformat()
    assert points[0]["date"] == (portfolio.today() - timedelta(days=30)).isoformat()


@pytest.mark.parametrize(
    "params",
    [
        {"from": "2026-12-05", "to": "2026-12-01"},
        {"from": "2025-01-01", "to": "2026-12-01"},
        {"from": "2026-02-30"},
    ],
    ids=["from after to", "more than 366 days", "invalid date"],
)
def test_an_invalid_range_returns_400(
    client: TestClient, setup: dict[str, int], params: dict[str, str]
) -> None:
    response = _get(client, "/me/portfolio/history", setup["elif"], **params)

    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("path", ["/me/portfolio", "/me/portfolio/history"])
def test_no_token_returns_401(client: TestClient, setup: dict[str, int], path: str) -> None:
    assert _get(client, path, None).status_code == 401
