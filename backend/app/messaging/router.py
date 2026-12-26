"""HTTP layer of the messaging module (US-05)."""

from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.models import User
from app.core.db import get_db
from app.messaging import service
from app.messaging.schemas import ConversationOut, MessageOut, NewConversation, NewMessage

router = APIRouter(tags=["Messaging"])


@router.get(
    "/conversations",
    operation_id="listConversations",
    response_model=list[ConversationOut],
    response_model_exclude_none=True,
    summary="List my conversations",
)
def list_conversations(
    user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[ConversationOut]:
    return [
        ConversationOut(id=conversation.id, otherUser=other, lastMessage=last)
        for conversation, other, last in service.list_conversations(db, user.id)
    ]


@router.post(
    "/conversations",
    operation_id="startConversation",
    status_code=201,
    response_model=ConversationOut,
    response_model_exclude_none=True,
    summary="Start a conversation with another collector",
)
def start_conversation(
    payload: NewConversation,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConversationOut:
    conversation, other = service.start_conversation(db, user=user, username=payload.username)
    return ConversationOut(id=conversation.id, otherUser=other.username)


@router.get(
    "/conversations/{conversationId}/messages",
    operation_id="listMessages",
    response_model=list[MessageOut],
    summary="Read the messages in a conversation",
)
def list_messages(
    conversation_id: int = Path(alias="conversationId"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MessageOut]:
    return [
        MessageOut(id=m.id, sender=sender, text=m.text, sentAt=m.sent_at)
        for m, sender in service.list_messages(db, conversation_id=conversation_id, user_id=user.id)
    ]


@router.post(
    "/conversations/{conversationId}/messages",
    operation_id="sendMessage",
    status_code=201,
    response_model=MessageOut,
    summary="Send a message",
)
def send_message(
    payload: NewMessage,
    conversation_id: int = Path(alias="conversationId"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageOut:
    message = service.send_message(
        db, conversation_id=conversation_id, sender=user, text=payload.text
    )
    return MessageOut(
        id=message.id, sender=user.username, text=message.text, sentAt=message.sent_at
    )
