"""FastAPI dependencies exposed by the auth module."""

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.db import get_db
from app.core.errors import ProblemError
from app.core.security import decode_access_token

_bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the authenticated user from the Bearer JWT, or raise 401."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise ProblemError(401, code="UNAUTHORIZED", detail="Authentication required.")

    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise ProblemError(401, code="UNAUTHORIZED", detail="Invalid or expired token.")

    user = db.get(User, user_id)
    if user is None:
        raise ProblemError(401, code="UNAUTHORIZED", detail="Invalid or expired token.")

    return user


def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> User | None:
    """Return the user of a valid Bearer token, or None for an anonymous request."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        return None
    user_id = decode_access_token(credentials.credentials)
    return db.get(User, user_id) if user_id is not None else None
