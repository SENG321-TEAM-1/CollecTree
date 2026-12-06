"""Tables owned by the offers module."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base

OFFER_STATUSES = ("PENDING", "ACCEPTED", "REJECTED", "WITHDRAWN", "CANCELLED")


class Offer(Base):
    __tablename__ = "offers"
    __table_args__ = (
        CheckConstraint(
            "status IN ('PENDING', 'ACCEPTED', 'REJECTED', 'WITHDRAWN', 'CANCELLED')",
            name="status_known",
        ),
        CheckConstraint("cash_amount >= 0", name="cash_amount_not_negative"),
        CheckConstraint("sender_id <> receiver_id", name="sender_is_not_receiver"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    sender_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    receiver_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    target_item_id: Mapped[int] = mapped_column(ForeignKey("collection_items.id"), index=True)
    cash_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default=text("0"))
    status: Mapped[str] = mapped_column(String(10), server_default=text("'PENDING'"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class OfferItem(Base):
    """An item the sender gives in exchange; the primary key stops duplicates in one offer."""

    __tablename__ = "offer_items"

    offer_id: Mapped[int] = mapped_column(ForeignKey("offers.id"), primary_key=True)
    item_id: Mapped[int] = mapped_column(ForeignKey("collection_items.id"), primary_key=True)
