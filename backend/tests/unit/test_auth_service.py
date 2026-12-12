"""Unit tests of the auth service (BR-01) on an in-memory SQLite database."""

from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth import service
from app.auth.models import User
from app.core.db import Base
from app.core.errors import ProblemError
from app.core.security import verify_password

pytestmark = pytest.mark.unit


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


def test_register_creates_the_user_with_a_hashed_password(db: Session) -> None:
    user = service.register(db, "berke", "Berke@Example.com", "s3cret-pass")

    assert user.id is not None
    assert user.email == "berke@example.com"
    assert verify_password("s3cret-pass", user.password_hash)


def test_username_check_ignores_case(db: Session) -> None:
    service.register(db, "Berke", "a@example.com", "s3cret-pass")

    with pytest.raises(ProblemError) as error:
        service.register(db, "bERKE", "b@example.com", "s3cret-pass")

    assert (error.value.status, error.value.code) == (409, "USERNAME_TAKEN")


def test_username_is_reported_before_email_when_both_are_taken(db: Session) -> None:
    service.register(db, "berke", "a@example.com", "s3cret-pass")
    service.register(db, "ata", "b@example.com", "s3cret-pass")

    with pytest.raises(ProblemError) as error:
        service.register(db, "berke", "b@example.com", "s3cret-pass")

    assert error.value.code == "USERNAME_TAKEN"


def test_database_constraint_is_the_last_safeguard(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Two requests at the same moment both pass the check; the unique index stops the second."""
    service.register(db, "berke", "a@example.com", "s3cret-pass")
    db.commit()
    monkeypatch.setattr(service, "_ensure_free", lambda *_: None)

    with pytest.raises(ProblemError) as error:
        service.register(db, "BERKE", "c@example.com", "s3cret-pass")

    assert (error.value.status, error.value.code) == (409, "ACCOUNT_EXISTS")
    assert db.query(User).count() == 1


def test_authenticate_returns_the_user_for_the_right_password(db: Session) -> None:
    user = service.register(db, "cagri", "cagri@example.com", "s3cret-pass")

    assert service.authenticate(db, "CAGRI@example.com", "s3cret-pass") is user


@pytest.mark.parametrize(
    ("email", "password"),
    [("cagri@example.com", "wrong-pass"), ("nobody@example.com", "s3cret-pass")],
)
def test_authenticate_raises_the_same_401_for_any_wrong_credentials(
    db: Session, email: str, password: str
) -> None:
    service.register(db, "cagri", "cagri@example.com", "s3cret-pass")

    with pytest.raises(ProblemError) as error:
        service.authenticate(db, email, password)

    assert error.value.status == 401
    assert error.value.code == "INVALID_CREDENTIALS"

