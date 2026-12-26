"""HTTP layer of the users module."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.users import service
from app.users.schemas import PublicProfileOut

router = APIRouter(tags=["Users"])


@router.get(
    "/users/{username}",
    operation_id="getUserProfile",
    response_model=PublicProfileOut,
    summary="Get a collector's public profile",
)
def get_user_profile(username: str, db: Session = Depends(get_db)) -> PublicProfileOut:
    return service.get_public_profile(db, username)
