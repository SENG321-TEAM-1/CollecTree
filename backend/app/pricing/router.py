"""HTTP layer of the pricing module."""

import datetime as dt

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.db import get_db
from app.core.errors import ProblemError
from app.pricing import portfolio as portfolios
from app.pricing.schemas import Portfolio, PortfolioPoint

router = APIRouter(tags=["Pricing"])

DEFAULT_HISTORY_DAYS = 30
MAX_HISTORY_DAYS = 366


@router.get(
    "/me/portfolio",
    operation_id="getMyPortfolio",
    response_model=Portfolio,
    summary="Get the total value and profit or loss of my collection",
)
def get_my_portfolio(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> Portfolio:
    totals = portfolios.portfolio(db, user.id)
    return Portfolio(
        itemCount=totals.item_count,
        totalPurchasePrice=float(totals.purchase_price),
        totalCurrentValue=float(totals.current_value),
        profitLoss=float(totals.profit_loss),
    )


@router.get(
    "/me/portfolio/history",
    operation_id="getMyPortfolioHistory",
    response_model=list[PortfolioPoint],
    summary="Get daily values of my collection for the profit and loss chart",
)
def get_my_portfolio_history(
    start: dt.date | None = Query(default=None, alias="from"),
    end: dt.date | None = Query(default=None, alias="to"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PortfolioPoint]:
    end = end or portfolios.today()
    start = start or end - dt.timedelta(days=DEFAULT_HISTORY_DAYS)
    if start > end:
        raise ProblemError(400, code="VALIDATION_ERROR", detail="'from' must not be after 'to'.")
    if (end - start).days >= MAX_HISTORY_DAYS:
        raise ProblemError(
            400,
            code="VALIDATION_ERROR",
            detail=f"The chart can show at most {MAX_HISTORY_DAYS} days.",
        )
    return [
        PortfolioPoint(
            date=point.day,
            totalPurchasePrice=float(point.purchase_price),
            totalCurrentValue=float(point.current_value),
        )
        for point in portfolios.history(db, user.id, start, end)
    ]
