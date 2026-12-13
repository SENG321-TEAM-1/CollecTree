from datetime import UTC, datetime, timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

pytestmark = pytest.mark.unit


def test_password_hash_is_not_the_password_and_can_be_verified() -> None:
    password_hash = hash_password("s3cret-pass")

    assert password_hash != "s3cret-pass"
    assert password_hash.startswith("$2")
    assert verify_password("s3cret-pass", password_hash)


def test_wrong_password_is_rejected() -> None:
    assert not verify_password("wrong-pass", hash_password("s3cret-pass"))


def test_malformed_hash_is_rejected() -> None:
    assert not verify_password("s3cret-pass", "not-a-bcrypt-hash")


def test_token_round_trip_returns_the_user_id() -> None:
    assert decode_access_token(create_access_token(42)) == 42


def test_expired_token_is_rejected() -> None:
    long_ago = datetime.now(UTC) - timedelta(days=1)

    assert decode_access_token(create_access_token(42, now=long_ago)) is None


def test_token_signed_with_another_secret_is_rejected() -> None:
    forged = jwt.encode({"sub": "42"}, "another-secret-of-enough-length!", algorithm="HS256")

    assert decode_access_token(forged) is None


def test_token_without_subject_is_rejected() -> None:
    settings = get_settings()
    token = jwt.encode(
        {"exp": datetime.now(UTC) + timedelta(minutes=5)}, settings.jwt_secret, algorithm="HS256"
    )

    assert decode_access_token(token) is None


def test_garbage_token_is_rejected() -> None:
    assert decode_access_token("not.a.token") is None
