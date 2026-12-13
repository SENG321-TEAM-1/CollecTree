"""API tests of POST /auth/register (US-01, #52)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.security import decode_access_token

pytestmark = pytest.mark.api

URL = "/api/v1/auth/register"


def _body(**changes: object) -> dict[str, object]:
    body: dict[str, object] = {
        "username": "berke_diecast",
        "email": "berke@example.com",
        "password": "s3cret-pass",
    }
    body.update(changes)
    return {key: value for key, value in body.items() if value is not None}


def test_valid_registration_returns_201_and_a_token_for_the_new_user(
    client: TestClient, db_session: Session
) -> None:
    response = client.post(URL, json=_body())

    assert response.status_code == 201
    user = db_session.scalars(select(User)).one()
    assert decode_access_token(response.json()["accessToken"]) == user.id
    assert user.username == "berke_diecast"


def test_password_is_stored_only_as_a_hash(client: TestClient, db_session: Session) -> None:
    client.post(URL, json=_body())

    user = db_session.scalars(select(User)).one()
    assert user.password_hash != "s3cret-pass"
    assert user.password_hash.startswith("$2")


def test_email_is_stored_in_lower_case(client: TestClient, db_session: Session) -> None:
    client.post(URL, json=_body(email="Berke@Example.COM"))

    assert db_session.scalars(select(User.email)).one() == "berke@example.com"


@pytest.mark.parametrize(
    ("second", "code"),
    [
        ({"email": "other@example.com"}, "USERNAME_TAKEN"),
        ({"username": "BERKE_DIECAST", "email": "other@example.com"}, "USERNAME_TAKEN"),
        ({"username": "someone_else"}, "EMAIL_TAKEN"),
        ({"username": "someone_else", "email": "BERKE@example.com"}, "EMAIL_TAKEN"),
    ],
)
def test_taken_username_or_email_returns_409(
    client: TestClient, second: dict[str, str], code: str
) -> None:
    assert client.post(URL, json=_body()).status_code == 201

    response = client.post(URL, json=_body(**second))

    assert response.status_code == 409
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["code"] == code


@pytest.mark.parametrize(
    "changes",
    [
        {"username": "ab"},
        {"username": "a" * 31},
        {"username": "has space"},
        {"username": "berke/diecast"},
        {"email": "not-an-email"},
        {"password": "short"},
        {"password": "ş" * 37},  # 37 characters, but 74 bytes
        {"username": None},
        {"email": None},
        {"password": None},
        {"role": "admin"},
    ],
)
def test_invalid_or_missing_field_returns_400(
    client: TestClient, db_session: Session, changes: dict[str, object]
) -> None:
    response = client.post(URL, json=_body(**changes))

    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert db_session.scalars(select(User)).all() == []


def test_longest_allowed_values_are_accepted(client: TestClient) -> None:
    response = client.post(URL, json=_body(username="a" * 30, password="p" * 72))

    assert response.status_code == 201


def test_registration_needs_no_token(client: TestClient) -> None:
    response = client.post(URL, json=_body(), headers={"Authorization": "Bearer nonsense"})

    assert response.status_code == 201
