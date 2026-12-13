"""Smoke test for the user and auth_headers fixtures."""

import pytest

from app.core.security import decode_access_token

pytestmark = pytest.mark.api


def test_auth_headers_carry_a_token_of_the_user(user, auth_headers):
    token = auth_headers["Authorization"].removeprefix("Bearer ")
    assert decode_access_token(token) == user.id
