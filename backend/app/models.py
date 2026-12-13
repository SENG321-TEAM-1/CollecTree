"""Imports every model so that `Base.metadata` holds the whole schema (used by Alembic)."""

from app.auth.models import User
from app.catalog.models import DiecastModel
from app.collection.models import CollectionItem
from app.messaging.models import Conversation, Message
from app.offers.models import Offer, OfferItem
from app.pricing.models import ExchangeRate, PriceSnapshot

__all__ = [
    "CollectionItem",
    "Conversation",
    "DiecastModel",
    "ExchangeRate",
    "Message",
    "Offer",
    "OfferItem",
    "PriceSnapshot",
    "User",
]
