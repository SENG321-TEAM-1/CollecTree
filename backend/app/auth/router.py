"""HTTP layer of the auth module."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth import service
from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.auth.schemas import LoginRequest, RegisterRequest, Token, UserOut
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


@router.post(
    "/login",
    operation_id="login",
    response_model=Token,
    summary="Log in and receive a token",
)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> Token:
    user = service.authenticate(db, body.email, body.password)
    return Token(accessToken=create_access_token(user.id))


@router.get(
    "/me",
    operation_id="getMe",
    response_model=UserOut,
    summary="Get the logged-in user",
)
def get_me(user: User = Depends(get_current_user)) -> UserOut:
    return UserOut(id=user.id, username=user.username)
