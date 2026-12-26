"""Request and response schemas of the messaging module (api/openapi.yaml)."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class NewConversation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    username: str = Field(min_length=1)


class NewMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str = Field(max_length=1000)

    @field_validator("text")
    @classmethod
    def not_blank(cls, value: str) -> str:
        """A message must contain more than spaces; surrounding spaces are removed."""
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty.")
        return value


class ConversationOut(BaseModel):
    id: int
    otherUser: str  # noqa: N815 (name from api/openapi.yaml)
    lastMessage: str | None = None  # noqa: N815


class MessageOut(BaseModel):
    id: int
    sender: str
    text: str
    sentAt: datetime  # noqa: N815
