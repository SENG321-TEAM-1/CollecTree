"""Business logic of the system module. Services do not know about HTTP."""

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.errors import ProblemError


def check_health(db: Session) -> dict[str, str]:
    """Return {"status": "ok"} when the database answers; otherwise raise a 503 Problem."""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        raise ProblemError(503, code="DATABASE_UNAVAILABLE") from exc
    return {"status": "ok"}
