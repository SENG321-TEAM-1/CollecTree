"""Tables owned by the catalog module."""

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class DiecastModel(Base):
    """One release in the shared catalogue (domain model, section 1.1; ADR-003)."""

    __tablename__ = "diecast_models"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    brand: Mapped[str] = mapped_column(String(50), index=True)
    scale: Mapped[str] = mapped_column(String(10))
    series: Mapped[str | None] = mapped_column(String(100))
    image_url: Mapped[str | None] = mapped_column(String(500))
    search_keyword: Mapped[str] = mapped_column(String(200), unique=True)
