"""Business logic of the users module (US-04, #62)."""

from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.collection import service as collection_service
from app.core.errors import ProblemError
from app.users.schemas import PublicProfileOut


def get_public_profile(db: Session, username: str) -> PublicProfileOut:
    """Return a collector's public profile and active item count, or raise 404."""
    user = auth_service.get_user_by_username(db, username)
    if user is None:
        raise ProblemError(404, code="USER_NOT_FOUND", detail="This user does not exist.")
    item_count = collection_service.count_active_items(db, user.id)
    return PublicProfileOut(id=user.id, username=user.username, itemCount=item_count)
