"""Business logic of the auth module: accounts, passwords and login tokens."""

from collections.abc import Iterable
from functools import cache

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.errors import ProblemError
from app.core.security import hash_password, verify_password


def _ensure_free(db: Session, username: str, email: str) -> None:
    """Raise 409 when the username or the email is already used, ignoring case (BR-01)."""
    taken = db.execute(
        select(func.lower(User.username), func.lower(User.email)).where(
            or_(
                func.lower(User.username) == username.lower(),
                func.lower(User.email) == email.lower(),
            )
        )
    ).all()
    if any(row[0] == username.lower() for row in taken):
        raise ProblemError(409, code="USERNAME_TAKEN", detail="This username is already used.")
    if taken:
        raise ProblemError(409, code="EMAIL_TAKEN", detail="This email is already registered.")


def get_user_by_username(db: Session, username: str) -> User | None:
    """Return the user with this username, ignoring case (BR-01), or None."""
    return db.scalar(select(User).where(func.lower(User.username) == username.lower()))


def usernames_by_id(db: Session, user_ids: Iterable[int]) -> dict[int, str]:
    """The usernames of these users, for modules that show who did something."""
    ids = set(user_ids)
    if not ids:
        return {}
    return dict(db.execute(select(User.id, User.username).where(User.id.in_(ids))).all())


def register(db: Session, username: str, email: str, password: str) -> User:
    """Create an account. The password is stored only as a bcrypt hash."""
    email = email.lower()
    _ensure_free(db, username, email)
    user = User(username=username, email=email, password_hash=hash_password(password))
    db.add(user)
    try:
        db.flush()
    except IntegrityError as exc:
        # Another request registered the same username or email at the same moment.
        db.rollback()
        raise ProblemError(
            409, code="ACCOUNT_EXISTS", detail="This username or email is already used."
        ) from exc
    return user


@cache
def _dummy_hash() -> str:
    """A bcrypt hash that matches no real password, made once on the first login."""
    return hash_password("no-account-has-this-password")


def authenticate(db: Session, email: str, password: str) -> User:
    """Return the user with this email and password, or raise 401 (US-06).

    The error does not say whether the email or the password was wrong. An unknown email
    still checks a bcrypt hash, so it takes as long as a wrong password.
    """
    user = db.scalar(select(User).where(func.lower(User.email) == email.lower()))
    if user is None:
        verify_password(password, _dummy_hash())
    elif verify_password(password, user.password_hash):
        return user
    raise ProblemError(
        401, code="INVALID_CREDENTIALS", detail="The email or password is incorrect."
    )
