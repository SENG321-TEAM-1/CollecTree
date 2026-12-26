"""API tests for /api/v1/offers and /api/v1/offers/{offerId} (US-09, #76)."""

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.core.security import create_access_token

pytestmark = pytest.mark.api

BASE = "/api/v1/offers"


@pytest.fixture
def offer_world(db_session: Session) -> dict[str, object]:
    users = {
        name: User(username=name, email=f"{name}@example.com", password_hash="x")
        for name in ("ata", "berke", "kemal")
    }
    model = DiecastModel(
        name="Skyline R34", brand="MiniGT", scale="1:64", search_keyword="r34-offers"
    )
    db_session.add_all([*users.values(), model])
    db_session.flush()

    def make_item(owner: User, *, open_for_trade: bool = True) -> CollectionItem:
        return CollectionItem(
            owner_id=owner.id,
            model_id=model.id,
            purchase_price=Decimal("400"),
            purchase_date=date(2026, 11, 1),
            open_for_trade=open_for_trade,
        )

    berke_open = make_item(users["berke"], open_for_trade=True)
    berke_closed = make_item(users["berke"], open_for_trade=False)
    ata_open = make_item(users["ata"], open_for_trade=True)
    kemal_open = make_item(users["kemal"], open_for_trade=True)
    db_session.add_all([berke_open, berke_closed, ata_open, kemal_open])
    db_session.commit()

    headers = {
        name: {"Authorization": f"Bearer {create_access_token(user.id)}"}
        for name, user in users.items()
    }
    return {
        "headers": headers,
        "berke_open": berke_open.id,
        "berke_closed": berke_closed.id,
        "ata_open": ata_open.id,
        "kemal_open": kemal_open.id,
    }


def _create(
    client: TestClient, headers: dict[str, str], payload: dict[str, object]
) -> dict[str, object]:
    response = client.post(BASE, json=payload, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_offers_endpoints_require_authentication(client: TestClient) -> None:
    assert client.get(BASE).status_code == 401
    assert client.post(BASE, json={"targetItemId": 1, "cashAmount": 100}).status_code == 401
    assert client.patch(f"{BASE}/1", json={"status": "ACCEPTED"}).status_code == 401


def test_create_offer_with_items_cash_or_both_and_list(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open: int = offer_world["berke_open"]  # type: ignore[assignment]
    ata_open: int = offer_world["ata_open"]  # type: ignore[assignment]

    cash_offer = _create(client, headers["ata"], {"targetItemId": berke_open, "cashAmount": 600})
    assert cash_offer["sender"] == "ata"
    assert cash_offer["receiver"] == "berke"
    assert cash_offer["offeredItemIds"] == []
    assert cash_offer["cashAmount"] == 600.0
    assert cash_offer["status"] == "PENDING"

    combo_offer = _create(
        client,
        headers["ata"],
        {"targetItemId": berke_open, "offeredItemIds": [ata_open], "cashAmount": 150},
    )
    assert combo_offer["offeredItemIds"] == [ata_open]
    assert combo_offer["cashAmount"] == 150.0

    ata_list = client.get(BASE, headers=headers["ata"])
    berke_list = client.get(BASE, headers=headers["berke"])
    kemal_list = client.get(BASE, headers=headers["kemal"])
    assert ata_list.status_code == 200
    assert [o["id"] for o in ata_list.json()] == [combo_offer["id"], cash_offer["id"]]
    assert len(berke_list.json()) == 2
    assert kemal_list.json() == []


def test_create_offer_validation_and_permission_errors(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open: int = offer_world["berke_open"]  # type: ignore[assignment]
    berke_closed: int = offer_world["berke_closed"]  # type: ignore[assignment]
    ata_open: int = offer_world["ata_open"]  # type: ignore[assignment]
    kemal_open: int = offer_world["kemal_open"]  # type: ignore[assignment]

    empty = client.post(
        BASE, json={"targetItemId": berke_open, "cashAmount": 0}, headers=headers["ata"]
    )
    assert empty.status_code == 400

    own_item = client.post(
        BASE, json={"targetItemId": ata_open, "cashAmount": 200}, headers=headers["ata"]
    )
    assert own_item.status_code == 403

    foreign_offered = client.post(
        BASE,
        json={"targetItemId": berke_open, "offeredItemIds": [kemal_open]},
        headers=headers["ata"],
    )
    assert foreign_offered.status_code == 403

    closed_target = client.post(
        BASE, json={"targetItemId": berke_closed, "cashAmount": 200}, headers=headers["ata"]
    )
    assert closed_target.status_code == 409
    assert closed_target.json()["code"] == "ITEM_NOT_OPEN_FOR_TRADE"

    missing_target = client.post(
        BASE, json={"targetItemId": 999999, "cashAmount": 200}, headers=headers["ata"]
    )
    assert missing_target.status_code == 404


def test_status_transition_permissions_and_invalid_transitions(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open: int = offer_world["berke_open"]  # type: ignore[assignment]

    offer = _create(client, headers["ata"], {"targetItemId": berke_open, "cashAmount": 500})
    offer_id = offer["id"]

    # Sender cannot accept/reject; third party cannot act; receiver cannot withdraw.
    assert (
        client.patch(
            f"{BASE}/{offer_id}", json={"status": "ACCEPTED"}, headers=headers["ata"]
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"{BASE}/{offer_id}", json={"status": "REJECTED"}, headers=headers["kemal"]
        ).status_code
        == 403
    )
    assert (
        client.patch(
            f"{BASE}/{offer_id}", json={"status": "WITHDRAWN"}, headers=headers["berke"]
        ).status_code
        == 403
    )
    # System-only CANCELLED cannot be requested by users (400).
    assert (
        client.patch(
            f"{BASE}/{offer_id}", json={"status": "CANCELLED"}, headers=headers["berke"]
        ).status_code
        == 400
    )

    withdrawn = client.patch(
        f"{BASE}/{offer_id}", json={"status": "WITHDRAWN"}, headers=headers["ata"]
    )
    assert withdrawn.status_code == 200
    assert withdrawn.json()["status"] == "WITHDRAWN"

    # Answering an already answered offer returns 409 OFFER_NOT_PENDING.
    after_withdraw = client.patch(
        f"{BASE}/{offer_id}", json={"status": "ACCEPTED"}, headers=headers["berke"]
    )
    assert after_withdraw.status_code == 409
    assert after_withdraw.json()["code"] == "OFFER_NOT_PENDING"


def test_accept_offer_cancels_competing_offers_and_closes_items(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open: int = offer_world["berke_open"]  # type: ignore[assignment]
    ata_open: int = offer_world["ata_open"]  # type: ignore[assignment]
    kemal_open: int = offer_world["kemal_open"]  # type: ignore[assignment]

    primary = _create(
        client,
        headers["ata"],
        {"targetItemId": berke_open, "offeredItemIds": [ata_open], "cashAmount": 100},
    )
    competing = _create(
        client,
        headers["kemal"],
        {"targetItemId": berke_open, "offeredItemIds": [kemal_open]},
    )

    accepted = client.patch(
        f"{BASE}/{primary['id']}", json={"status": "ACCEPTED"}, headers=headers["berke"]
    )
    assert accepted.status_code == 200
    assert accepted.json()["status"] == "ACCEPTED"

    kemal_offers = {o["id"]: o for o in client.get(BASE, headers=headers["kemal"]).json()}
    assert kemal_offers[competing["id"]]["status"] == "CANCELLED"

    # Items of the accepted offer are now closed for trade (BR-17).
    berke_items = {i["id"]: i for i in client.get("/api/v1/users/berke/items").json()}
    ata_items = {i["id"]: i for i in client.get("/api/v1/users/ata/items").json()}
    assert berke_items[berke_open]["openForTrade"] is False
    assert ata_items[ata_open]["openForTrade"] is False

    # Note BR-05 / BR-18 integration: closed item cannot receive new offers (409).
    new_offer = client.post(
        BASE, json={"targetItemId": berke_open, "cashAmount": 300}, headers=headers["kemal"]
    )
    assert new_offer.status_code == 409


# ---------------------------------------------------------------- US-09.T (#86)


def test_the_receiver_rejects_an_offer(client: TestClient, offer_world: dict[str, object]) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    offer = _create(
        client, headers["ata"], {"targetItemId": offer_world["berke_open"], "cashAmount": 500}
    )

    rejected = client.patch(
        f"{BASE}/{offer['id']}", json={"status": "REJECTED"}, headers=headers["berke"]
    )

    assert rejected.status_code == 200
    assert rejected.json()["status"] == "REJECTED"
    ata_offers = {o["id"]: o for o in client.get(BASE, headers=headers["ata"]).json()}
    assert ata_offers[offer["id"]]["status"] == "REJECTED"


def test_a_missing_offer_is_not_found(client: TestClient, offer_world: dict[str, object]) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]

    response = client.patch(f"{BASE}/999999", json={"status": "ACCEPTED"}, headers=headers["berke"])

    assert response.status_code == 404
    assert response.json()["code"] == "OFFER_NOT_FOUND"


@pytest.mark.parametrize("cash", [-1, -100.5])
def test_a_negative_cash_amount_is_rejected(
    client: TestClient, offer_world: dict[str, object], cash: float
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]

    response = client.post(
        BASE,
        json={
            "targetItemId": offer_world["berke_open"],
            "offeredItemIds": [offer_world["ata_open"]],
            "cashAmount": cash,
        },
        headers=headers["ata"],
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    ("answer", "answered_by", "next_status", "next_by"),
    [
        ("ACCEPTED", "berke", "REJECTED", "berke"),
        ("ACCEPTED", "berke", "WITHDRAWN", "ata"),
        ("REJECTED", "berke", "ACCEPTED", "berke"),
        ("REJECTED", "berke", "WITHDRAWN", "ata"),
        ("WITHDRAWN", "ata", "WITHDRAWN", "ata"),
    ],
)
def test_an_answered_offer_cannot_be_changed_again(
    client: TestClient,
    offer_world: dict[str, object],
    answer: str,
    answered_by: str,
    next_status: str,
    next_by: str,
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    offer = _create(
        client, headers["ata"], {"targetItemId": offer_world["berke_open"], "cashAmount": 500}
    )
    url = f"{BASE}/{offer['id']}"
    assert (
        client.patch(url, json={"status": answer}, headers=headers[answered_by]).status_code == 200
    )

    again = client.patch(url, json={"status": next_status}, headers=headers[next_by])

    assert again.status_code == 409
    assert again.json()["code"] == "OFFER_NOT_PENDING"


def test_a_cancelled_offer_cannot_be_changed(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open = offer_world["berke_open"]
    primary = _create(client, headers["ata"], {"targetItemId": berke_open, "cashAmount": 500})
    competing = _create(client, headers["kemal"], {"targetItemId": berke_open, "cashAmount": 400})
    client.patch(f"{BASE}/{primary['id']}", json={"status": "ACCEPTED"}, headers=headers["berke"])

    url = f"{BASE}/{competing['id']}"
    withdraw = client.patch(url, json={"status": "WITHDRAWN"}, headers=headers["kemal"])
    accept = client.patch(url, json={"status": "ACCEPTED"}, headers=headers["berke"])

    assert withdraw.status_code == 409
    assert accept.status_code == 409
    assert withdraw.json()["code"] == "OFFER_NOT_PENDING"


def test_accepting_cancels_pending_offers_that_offer_one_of_its_items(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    """BR-16 for an offered item: ata offers the same item in two offers."""
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    ata_open = offer_world["ata_open"]
    to_berke = _create(
        client,
        headers["ata"],
        {"targetItemId": offer_world["berke_open"], "offeredItemIds": [ata_open]},
    )
    to_kemal = _create(
        client,
        headers["ata"],
        {"targetItemId": offer_world["kemal_open"], "offeredItemIds": [ata_open]},
    )

    accepted = client.patch(
        f"{BASE}/{to_berke['id']}", json={"status": "ACCEPTED"}, headers=headers["berke"]
    )

    assert accepted.status_code == 200
    ata_offers = {o["id"]: o["status"] for o in client.get(BASE, headers=headers["ata"]).json()}
    assert ata_offers == {to_berke["id"]: "ACCEPTED", to_kemal["id"]: "CANCELLED"}


def test_accepting_an_offer_does_not_move_the_items(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open = offer_world["berke_open"]
    ata_open = offer_world["ata_open"]
    offer = _create(
        client,
        headers["ata"],
        {"targetItemId": berke_open, "offeredItemIds": [ata_open], "cashAmount": 100},
    )

    client.patch(f"{BASE}/{offer['id']}", json={"status": "ACCEPTED"}, headers=headers["berke"])

    berke_ids = {i["id"] for i in client.get("/api/v1/users/berke/items").json()}
    ata_ids = {i["id"] for i in client.get("/api/v1/users/ata/items").json()}
    assert berke_open in berke_ids
    assert ata_open in ata_ids


def test_an_item_in_a_pending_offer_cannot_be_removed(
    client: TestClient, offer_world: dict[str, object]
) -> None:
    """US-07 / BR-05 through the API: neither the target nor an offered item."""
    headers: dict[str, dict[str, str]] = offer_world["headers"]  # type: ignore[assignment]
    berke_open = offer_world["berke_open"]
    ata_open = offer_world["ata_open"]
    _create(client, headers["ata"], {"targetItemId": berke_open, "offeredItemIds": [ata_open]})

    remove_target = client.delete(f"/api/v1/items/{berke_open}", headers=headers["berke"])
    remove_offered = client.delete(f"/api/v1/items/{ata_open}", headers=headers["ata"])

    assert remove_target.status_code == 409
    assert remove_offered.status_code == 409
    assert remove_target.json()["code"] == "ITEM_IN_PENDING_OFFER"
