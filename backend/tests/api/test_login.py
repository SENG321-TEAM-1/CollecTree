"""API tests of POST /auth/login and GET /auth/me (US-06, #57)."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.auth import service
from app.core.security import create_access_token, decode_access_token

pytestmark = pytest.mark.api

LOGIN = "/api/v1/auth/login"
ME = "/api/v1/auth/me"


@pytest.fixture
def user_id(db_session: Session) -> int:
    user = service.register(db_session, "cagri_dev", "cagri@example.com", "s3cret-pass")
    db_session.commit()
    return user.id


def test_correct_credentials_return_200_and_a_token(client: TestClient, user_id: int) -> None:
    response = client.post(LOGIN, json={"email": "cagri@example.com", "password": "s3cret-pass"})

    assert response.status_code == 200
    assert decode_access_token(response.json()["accessToken"]) == user_id


def test_the_email_is_matched_ignoring_case(client: TestClient, user_id: int) -> None:
    response = client.post(LOGIN, json={"email": "Cagri@Example.COM", "password": "s3cret-pass"})

    assert response.status_code == 200


@pytest.mark.parametrize(
    "body",
    [
        {"email": "cagri@example.com", "password": "wrong-pass"},
        {"email": "nobody@example.com", "password": "s3cret-pass"},
    ],
    ids=["wrong password", "unknown email"],
)
def test_wrong_credentials_return_the_same_401(
    client: TestClient, user_id: int, body: dict[str, str]
) -> None:
    response = client.post(LOGIN, json=body)

    assert response.status_code == 401
    assert response.json()["code"] == "INVALID_CREDENTIALS"
    assert response.json()["detail"] == "The email or password is incorrect."


def test_a_missing_password_returns_400(client: TestClient) -> None:
    response = client.post(LOGIN, json={"email": "cagri@example.com"})

    assert response.status_code == 400


def test_me_returns_the_logged_in_user(client: TestClient, user_id: int) -> None:
    token = create_access_token(user_id)

    response = client.get(ME, headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    assert response.json() == {"id": user_id, "username": "cagri_dev"}


@pytest.mark.parametrize(
    "headers",
    [{}, {"Authorization": "Bearer not-a-token"}],
    ids=["no token", "invalid token"],
)
def test_me_without_a_valid_token_returns_401(client: TestClient, headers: dict[str, str]) -> None:
    response = client.get(ME, headers=headers)

    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"
