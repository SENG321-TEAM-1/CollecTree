"""API tests for GET /api/v1/users/{username}/items (listUserItems, #169)."""

from datetime import UTC, date, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth.models import User
from app.catalog import service as catalog
from app.collection.models import CollectionItem
from app.core.db import Base
from app.core.security import create_access_token, hash_password
from app.pricing import service as pricing


@pytest.fixture
def collection_setup(client: TestClient, db_session: Session) -> dict[str, object]:
    Base.metadata.create_all(db_session.get_bind())
    owner = User(
        username="ata_minigt",
        email="ata@collectree.dev",
        password_hash=hash_password("password123"),
    )
    other = User(
        username="berke_diecast",
        email="berke@collectree.dev",
        password_hash=hash_password("password123"),
    )
    db_session.add_all([owner, other])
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
                name="Ferrari Enzo Red",
                brand="Hot Wheels",
                scale="1:18",
                series=None,
                search_keyword="hot wheels 1:18 ferrari enzo red",
            ),
        ],
    )
    db_session.flush()

    skyline_id = ids["mini gt skyline r34 (762,mgt00762)"]
    enzo_id = ids["hot wheels 1:18 ferrari enzo red"]

    pricing.save_seed_prices(
        db_session,
        [
            pricing.SeedPrice(
                model_id=skyline_id,
                price_try=Decimal("850.00"),
                price_date=date(2026, 11, 21),
            ),
        ],
    )

    older = CollectionItem(
        owner_id=owner.id,
        model_id=skyline_id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        open_for_trade=True,
        added_at=datetime(2026, 11, 1, 10, 0, tzinfo=UTC),
    )
    newer = CollectionItem(
        owner_id=owner.id,
        model_id=enzo_id,
        purchase_price=Decimal("4200.00"),
        purchase_date=date(2026, 10, 20),
        open_for_trade=False,
        added_at=datetime(2026, 11, 5, 10, 0, tzinfo=UTC),
    )
    removed = CollectionItem(
        owner_id=owner.id,
        model_id=skyline_id,
        purchase_price=Decimal("400.00"),
        purchase_date=date(2026, 8, 1),
        added_at=datetime(2026, 11, 6, 10, 0, tzinfo=UTC),
        removed_at=datetime(2026, 11, 7, 10, 0, tzinfo=UTC),
    )
    db_session.add_all([older, newer, removed])
    db_session.commit()

    return {
        "client": client,
        "owner_token": create_access_token(owner.id),
        "other_token": create_access_token(other.id),
        "older_id": older.id,
        "newer_id": newer.id,
    }


@pytest.mark.api
def test_owner_sees_purchase_price_and_date_and_newest_first(
    collection_setup: dict[str, object],
) -> None:
    client: TestClient = collection_setup["client"]  # type: ignore[assignment]
    owner_token: str = collection_setup["owner_token"]  # type: ignore[assignment]

    response = client.get(
        "/api/v1/users/ata_minigt/items",
        headers={"Authorization": f"Bearer {owner_token}"},
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 2
    assert [item["id"] for item in body] == [
        collection_setup["newer_id"],
        collection_setup["older_id"],
    ]

    # Newest item (Ferrari Enzo) has no market price yet (BR-14 -> currentPrice: null)
    assert body[0]["purchasePrice"] == 4200.0
    assert body[0]["purchaseDate"] == "2026-10-20"
    assert "currentPrice" in body[0]["model"]
    assert body[0]["model"]["currentPrice"] is None

    # Older item (Skyline) has market price
    assert body[1]["purchasePrice"] == 450.0
    assert body[1]["purchaseDate"] == "2026-09-14"
    assert body[1]["model"]["currentPrice"] == 850.0


@pytest.mark.api
def test_anonymous_and_other_user_do_not_see_purchase_fields(
    collection_setup: dict[str, object],
) -> None:
    client: TestClient = collection_setup["client"]  # type: ignore[assignment]
    other_token: str = collection_setup["other_token"]  # type: ignore[assignment]

    for headers in ({}, {"Authorization": f"Bearer {other_token}"}):
        response = client.get("/api/v1/users/ata_minigt/items", headers=headers)
        assert response.status_code == 200
        body = response.json()
        assert len(body) == 2
        for item in body:
            assert "purchasePrice" not in item
            assert "purchaseDate" not in item


@pytest.mark.api
def test_username_and_brand_filter_are_case_insensitive(
    collection_setup: dict[str, object],
) -> None:
    client: TestClient = collection_setup["client"]  # type: ignore[assignment]

    response = client.get(
        "/api/v1/users/ATA_MINIGT/items",
        params={"brand": "minigt"},
    )
    assert response.status_code == 200
    body = response.json()
    assert len(body) == 1
    assert body[0]["model"]["brand"] == "MiniGT"


@pytest.mark.api
def test_limit_over_50_returns_400_and_unknown_user_returns_404(
    collection_setup: dict[str, object],
) -> None:
    client: TestClient = collection_setup["client"]  # type: ignore[assignment]

    bad_limit = client.get("/api/v1/users/ata_minigt/items", params={"limit": 51})
    assert bad_limit.status_code == 400
    assert bad_limit.headers["content-type"].startswith("application/problem+json")
    assert bad_limit.json()["code"] == "VALIDATION_ERROR"

    missing = client.get("/api/v1/users/nobody_here/items")
    assert missing.status_code == 404
    assert missing.headers["content-type"].startswith("application/problem+json")
    assert missing.json()["code"] == "USER_NOT_FOUND"
