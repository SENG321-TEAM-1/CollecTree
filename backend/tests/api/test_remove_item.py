"""API tests of DELETE /items/{itemId} (deleteItem, US-07, #60)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.security import create_access_token
from app.offers.models import Offer, OfferItem

pytestmark = pytest.mark.api


@pytest.fixture
def setup(db_session: Session) -> dict[str, int]:
    """Feyza owns two items; Ata owns nothing."""
    feyza = User(username="feyza", email="feyza@example.com", password_hash="x")
    ata = User(username="ata", email="ata@example.com", password_hash="x")
    model = DiecastModel(name="Skyline R34", brand="MiniGT", scale="1:64", search_keyword="r34")
    db_session.add_all([feyza, ata, model])
    db_session.flush()
    items = [
        CollectionItem(
            owner_id=feyza.id,
            model_id=model.id,
            purchase_price=Decimal("450.00"),
            purchase_date=date(2026, 9, 14),
            open_for_trade=True,
        )
        for _ in range(2)
    ]
    db_session.add_all(items)
    db_session.commit()
    return {"feyza": feyza.id, "ata": ata.id, "item": items[0].id, "other": items[1].id}


def _delete(client: TestClient, item_id: int, user_id: int | None) -> object:
    headers = {"Authorization": f"Bearer {create_access_token(user_id)}"} if user_id else {}
    return client.delete(f"/api/v1/items/{item_id}", headers=headers)


def test_the_owner_removes_an_item(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    response = _delete(client, setup["item"], setup["feyza"])

    assert response.status_code == 204
    assert response.content == b""
    item = db_session.get(CollectionItem, setup["item"])
    assert item is not None  # soft delete: the row stays for the portfolio history
    assert item.removed_at is not None
    assert db_session.get(CollectionItem, setup["other"]).removed_at is None


def test_a_removed_item_cannot_be_removed_again(client: TestClient, setup: dict[str, int]) -> None:
    _delete(client, setup["item"], setup["feyza"])

    response = _delete(client, setup["item"], setup["feyza"])

    assert response.status_code == 404
    assert response.json()["code"] == "ITEM_NOT_FOUND"


def test_another_users_item_returns_403(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    response = _delete(client, setup["item"], setup["ata"])

    assert response.status_code == 403
    assert response.json()["code"] == "NOT_ITEM_OWNER"
    assert db_session.get(CollectionItem, setup["item"]).removed_at is None


def test_an_unknown_item_returns_404(client: TestClient, setup: dict[str, int]) -> None:
    response = _delete(client, 9999, setup["feyza"])

    assert response.status_code == 404
    assert response.json()["code"] == "ITEM_NOT_FOUND"


def test_no_token_returns_401(client: TestClient, setup: dict[str, int]) -> None:
    response = _delete(client, setup["item"], None)

    assert response.status_code == 401


def _offer(db_session: Session, setup: dict[str, int], status: str = "PENDING") -> Offer:
    offer = Offer(
        sender_id=setup["ata"],
        receiver_id=setup["feyza"],
        target_item_id=setup["other"],
        status=status,
    )
    db_session.add(offer)
    db_session.flush()
    return offer


def test_the_target_of_a_pending_offer_returns_409(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    _offer(db_session, setup)
    db_session.commit()

    response = _delete(client, setup["other"], setup["feyza"])

    assert response.status_code == 409
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "ITEM_IN_PENDING_OFFER"
    assert db_session.get(CollectionItem, setup["other"]).removed_at is None


def test_an_item_offered_in_a_pending_offer_returns_409(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    offer = _offer(db_session, setup)
    db_session.add(OfferItem(offer_id=offer.id, item_id=setup["item"]))
    db_session.commit()

    response = _delete(client, setup["item"], setup["feyza"])

    assert response.status_code == 409
    assert response.json()["code"] == "ITEM_IN_PENDING_OFFER"


def test_an_item_of_an_answered_offer_can_be_removed(
    client: TestClient, setup: dict[str, int], db_session: Session
) -> None:
    _offer(db_session, setup, status="REJECTED")
    db_session.commit()

    response = _delete(client, setup["other"], setup["feyza"])

    assert response.status_code == 204
