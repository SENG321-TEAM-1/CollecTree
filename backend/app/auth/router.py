"""HTTP layer of the auth module."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.schemas import RegisterRequest, Token
from app.core.db import get_db
from app.core.security import create_access_token

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    operation_id="register",
    status_code=status.HTTP_201_CREATED,
    response_model=Token,
    summary="Create a new account",
)
def register(body: RegisterRequest, db: Session = Depends(get_db)) -> Token:
    user = service.register(db, body.username, body.email, body.password)
    return Token(accessToken=create_access_token(user.id))
