"""HTTP layer of the system module: reads the request, calls the service, returns the response."""

from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.system import service

router = APIRouter(tags=["System"])


class Health(BaseModel):
    status: Literal["ok"]


@router.get("/health", operation_id="getHealth", response_model=Health)
def get_health(db: Session = Depends(get_db)) -> dict[str, str]:
    return service.check_health(db)
