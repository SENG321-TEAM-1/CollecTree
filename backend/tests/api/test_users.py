"""API tests for GET /api/v1/users/{username} (getUserProfile, US-04, #62)."""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth.models import User
from app.catalog import service as catalog
from app.collection.models import CollectionItem
from app.core.security import hash_password

pytestmark = pytest.mark.api


@pytest.fixture
def collector(db_session: Session) -> User:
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
                name="Nissan Skyline GT-R (R34)",
                brand="MiniGT",
                scale="1:64",
                series="Kaido House",
                search_keyword="mini gt skyline r34",
            ),
            catalog.NewModel(
                name="Porsche 911 GT3 RS",
                brand="Tarmac",
                scale="1:43",
                series="Global64",
                search_keyword="tarmac porsche 911 gt3 rs",
            ),
        ],
    )
    db_session.flush()
    model_id = ids["mini gt skyline r34"]
    second_model_id = ids["tarmac porsche 911 gt3 rs"]
    active = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        open_for_trade=True,
        added_at=datetime(2026, 11, 1, 10, 0, tzinfo=UTC),
    )
    second_active = CollectionItem(
        owner_id=user.id,
        model_id=second_model_id,
        purchase_price=Decimal("600.00"),
        purchase_date=date(2026, 9, 20),
        open_for_trade=False,
        added_at=datetime(2026, 11, 2, 10, 0, tzinfo=UTC),
    )
    removed = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("400.00"),
        purchase_date=date(2026, 8, 1),
        added_at=datetime(2026, 11, 3, 10, 0, tzinfo=UTC),
        removed_at=datetime(2026, 11, 4, 10, 0, tzinfo=UTC),
    )
    db_session.add_all([active, second_active, removed])
    db_session.commit()
    return user


def test_public_profile_is_readable_without_login(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ata_minigt")

    assert response.status_code == 200
    assert response.json() == {
        "id": collector.id,
        "username": "ata_minigt",
        "itemCount": 2,
    }


def test_public_profile_lookup_is_case_insensitive(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ATA_MINIGT")

    assert response.status_code == 200
    assert response.json()["id"] == collector.id
    assert response.json()["username"] == "ata_minigt"
    assert response.json()["itemCount"] == 2


def test_public_profile_returns_404_for_unknown_user(client: TestClient) -> None:
    response = client.get("/api/v1/users/nobody_here")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "USER_NOT_FOUND"


def test_public_items_filter_by_scale(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ata_minigt/items", params={"scale": "1:64"})

    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["model"]["scale"] == "1:64"
    assert items[0]["model"]["name"] == "Nissan Skyline GT-R (R34)"


def test_public_items_filter_by_series(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ata_minigt/items", params={"series": "Global64"})

    assert response.status_code == 200
    items = response.json()
    assert len(items) == 1
    assert items[0]["model"]["series"] == "Global64"
    assert items[0]["model"]["name"] == "Porsche 911 GT3 RS"


def test_public_items_expose_open_for_trade_to_anonymous_visitors(
    client: TestClient, collector: User
) -> None:
    response = client.get("/api/v1/users/ata_minigt/items")

    assert response.status_code == 200
    items = response.json()
    by_name = {item["model"]["name"]: item for item in items}

    assert by_name["Nissan Skyline GT-R (R34)"]["openForTrade"] is True
    assert by_name["Porsche 911 GT3 RS"]["openForTrade"] is False

