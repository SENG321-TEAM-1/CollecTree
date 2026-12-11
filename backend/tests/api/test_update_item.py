"""API tests of PATCH /items/{itemId} (updateItem, US-10, #150)."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import app.models  # noqa: F401  (registers every table)
from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.db import Base
from app.core.security import create_access_token
from app.offers.models import Offer
from app.pricing import service as pricing

pytestmark = pytest.mark.api


@pytest.fixture
def setup(db_session: Session) -> dict[str, int]:
    """Berke owns one open item with a market price; Ata owns nothing."""
    Base.metadata.create_all(db_session.get_bind())
    berke = User(username="berke", email="berke@example.com", password_hash="x")
    ata = User(username="ata", email="ata@example.com", password_hash="x")
    model = DiecastModel(name="Skyline R34", brand="MiniGT", scale="1:64", search_keyword="r34")
    db_session.add_all([berke, ata, model])
    db_session.flush()
    item = CollectionItem(
        owner_id=berke.id,
        model_id=model.id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        open_for_trade=True,
    )
    db_session.add(item)
    pricing.save_seed_prices(
        db_session,
        [
            pricing.SeedPrice(
                model_id=model.id, price_try=Decimal("570.50"), price_date=date(2026, 12, 1)
            )
        ],
    )
    db_session.commit()
    return {"berke": berke.id, "ata": ata.id, "item": item.id}


def _patch(client: TestClient, item_id: int, body: object, user_id: int | None) -> object:
    headers = {"Authorization": f"Bearer {create_access_token(user_id)}"} if user_id else {}
    return client.patch(f"/api/v1/items/{item_id}", json=body, headers=headers)


def test_the_owner_changes_only_the_fields_sent(client: TestClient, setup: dict[str, int]) -> None:
    response = _patch(client, setup["item"], {"purchasePrice": 420}, setup["berke"])

    assert response.status_code == 200
    body = response.json()
    assert body["purchasePrice"] == 420.0
    assert body["purchaseDate"] == "2026-09-14"
    assert body["openForTrade"] is True
    assert body["owner"] == "berke"
    assert body["model"]["currentPrice"] == 570.5


def test_the_owner_changes_every_field(client: TestClient, setup: dict[str, int]) -> None:
    changes = {"purchasePrice": 0, "purchaseDate": "2026-10-01", "openForTrade": False}

    response = _patch(client, setup["item"], changes, setup["berke"])

    assert response.status_code == 200
    body = response.json()
    assert (body["purchasePrice"], body["purchaseDate"], body["openForTrade"]) == (
        0.0,
        "2026-10-01",
        False,
    )


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"purchasePrice": -1},
        {"purchasePrice": 1.234},
        {"purchasePrice": None},
        {"purchaseDate": "2026-02-30"},
        {"modelId": 2},
        {"colour": "red"},
    ],
    ids=["empty", "negative price", "three decimals", "null", "invalid date", "model", "unknown"],
)
def test_invalid_changes_return_400(
    client: TestClient, setup: dict[str, int], body: dict[str, object]
) -> None:
    response = _patch(client, setup["item"], body, setup["berke"])

    assert response.status_code == 400


def test_a_future_purchase_date_returns_400(client: TestClient, setup: dict[str, int]) -> None:
    tomorrow = datetime.now(ZoneInfo("Europe/Istanbul")).date() + timedelta(days=1)

    response = _patch(client, setup["item"], {"purchaseDate": tomorrow.isoformat()}, setup["berke"])

    assert response.status_code == 400


def test_another_users_item_returns_403(client: TestClient, setup: dict[str, int]) -> None:
    response = _patch(client, setup["item"], {"purchasePrice": 1}, setup["ata"])

    assert response.status_code == 403
    assert response.json()["code"] == "NOT_ITEM_OWNER"


def test_an_unknown_item_returns_404(client: TestClient, setup: dict[str, int]) -> None:
    response = _patch(client, 9999, {"purchasePrice": 1}, setup["berke"])

    assert response.status_code == 404
    assert response.json()["code"] == "ITEM_NOT_FOUND"


def test_a_removed_item_returns_404(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    db_session.get(CollectionItem, setup["item"]).removed_at = datetime.now(ZoneInfo("UTC"))
    db_session.commit()

    response = _patch(client, setup["item"], {"purchasePrice": 1}, setup["berke"])

    assert response.status_code == 404


def test_no_token_returns_401(client: TestClient, setup: dict[str, int]) -> None:
    response = _patch(client, setup["item"], {"purchasePrice": 1}, None)

    assert response.status_code == 401


def _pending_offer(db_session: Session, setup: dict[str, int], status: str = "PENDING") -> None:
    db_session.add(
        Offer(
            sender_id=setup["ata"],
            receiver_id=setup["berke"],
            target_item_id=setup["item"],
            status=status,
        )
    )
    db_session.commit()


def test_closing_for_trade_with_a_pending_offer_returns_409(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    _pending_offer(db_session, setup)

    response = _patch(client, setup["item"], {"openForTrade": False}, setup["berke"])

    assert response.status_code == 409
    assert response.json()["code"] == "ITEM_HAS_PENDING_OFFERS"
    assert db_session.get(CollectionItem, setup["item"]).open_for_trade is True


def test_a_pending_offer_does_not_block_other_changes(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    _pending_offer(db_session, setup)

    response = _patch(client, setup["item"], {"purchasePrice": 400}, setup["berke"])

    assert response.status_code == 200


def test_closing_for_trade_after_the_offer_is_answered_works(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    _pending_offer(db_session, setup, status="REJECTED")

    response = _patch(client, setup["item"], {"openForTrade": False}, setup["berke"])

    assert response.status_code == 200
    assert response.json()["openForTrade"] is False
