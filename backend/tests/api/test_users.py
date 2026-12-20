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
                search_keyword="mini gt skyline r34",
            ),
        ],
    )
    db_session.flush()
    model_id = ids["mini gt skyline r34"]
    active = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("450.00"),
        purchase_date=date(2026, 9, 14),
        added_at=datetime(2026, 11, 1, 10, 0, tzinfo=UTC),
    )
    removed = CollectionItem(
        owner_id=user.id,
        model_id=model_id,
        purchase_price=Decimal("400.00"),
        purchase_date=date(2026, 8, 1),
        added_at=datetime(2026, 11, 2, 10, 0, tzinfo=UTC),
        removed_at=datetime(2026, 11, 3, 10, 0, tzinfo=UTC),
    )
    db_session.add_all([active, removed])
    db_session.commit()
    return user


def test_public_profile_is_readable_without_login(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ata_minigt")

    assert response.status_code == 200
    assert response.json() == {
        "id": collector.id,
        "username": "ata_minigt",
        "itemCount": 1,
    }


def test_public_profile_lookup_is_case_insensitive(client: TestClient, collector: User) -> None:
    response = client.get("/api/v1/users/ATA_MINIGT")

    assert response.status_code == 200
    assert response.json()["id"] == collector.id
    assert response.json()["username"] == "ata_minigt"
    assert response.json()["itemCount"] == 1


def test_public_profile_returns_404_for_unknown_user(client: TestClient) -> None:
    response = client.get("/api/v1/users/nobody_here")

    assert response.status_code == 404
    assert response.headers["content-type"].startswith("application/problem+json")
    assert response.json()["code"] == "USER_NOT_FOUND"
