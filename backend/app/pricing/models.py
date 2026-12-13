"""Tables owned by the pricing module."""

from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class ExchangeRate(Base):
    """The USD to TRY rate of one day (TCMB, ADR-003)."""

    __tablename__ = "exchange_rates"

    rate_date: Mapped[date] = mapped_column(Date, primary_key=True)
    usd_to_try: Mapped[Decimal] = mapped_column(Numeric(12, 4))
    source: Mapped[str] = mapped_column(String(20))
    is_stale: Mapped[bool] = mapped_column(Boolean, server_default=false())
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class PriceSnapshot(Base):
    """The new-in-box market price of a model on one day (BR-13, BR-15)."""

    __tablename__ = "price_snapshots"
    __table_args__ = (
        UniqueConstraint("model_id", "price_date", name="uq_price_snapshots_model_day"),
        CheckConstraint("source IN ('ebay', 'seed', 'mock')", name="source_known"),
        CheckConstraint("price_try >= 0", name="price_try_not_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    model_id: Mapped[int] = mapped_column(ForeignKey("diecast_models.id"))
    price_date: Mapped[date] = mapped_column(Date)
    price_usd: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    price_try: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    rate_date: Mapped[date | None] = mapped_column(ForeignKey("exchange_rates.rate_date"))
    source: Mapped[str] = mapped_column(String(10))
    sample_size: Mapped[int | None] = mapped_column(Integer)
    fetched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
