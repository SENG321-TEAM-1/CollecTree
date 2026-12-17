"""Business logic of the messaging module (US-05).

Rules (docs/architecture/domain-model.md):
- BR-11: only the two users of a conversation can read or send its messages (403).
- BR-12: at most one conversation between two users (409); none with oneself (400).
"""

from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import service as auth_service
from app.auth.models import User
from app.core.errors import ProblemError
from app.messaging.models import Conversation, Message


def _ordered_pair(first_id: int, second_id: int) -> tuple[int, int]:
    """The database keeps the smaller user id in user_a_id (constraint `users_ordered`)."""
    return (first_id, second_id) if first_id < second_id else (second_id, first_id)


def other_user_id(conversation: Conversation, user_id: int) -> int:
    return conversation.user_b_id if conversation.user_a_id == user_id else conversation.user_a_id


def find_conversation(db: Session, first_id: int, second_id: int) -> Conversation | None:
    user_a_id, user_b_id = _ordered_pair(first_id, second_id)
    return db.scalar(
        select(Conversation).where(
            Conversation.user_a_id == user_a_id, Conversation.user_b_id == user_b_id
        )
    )


def start_conversation(db: Session, *, user: User, username: str) -> tuple[Conversation, User]:
    """Start a conversation between `user` and the collector `username` (BR-12)."""
    other = auth_service.get_user_by_username(db, username)
    if other is None:
        raise ProblemError(404, code="USER_NOT_FOUND", detail="This user does not exist.")
    if other.id == user.id:
        raise ProblemError(
            400,
            title="Invalid conversation",
            code="VALIDATION_ERROR",
            detail="You cannot start a conversation with yourself.",
        )

    conflict = ProblemError(
        409,
        code="CONVERSATION_EXISTS",
        detail="You already have a conversation with this user.",
    )
    if find_conversation(db, user.id, other.id) is not None:
        raise conflict

    user_a_id, user_b_id = _ordered_pair(user.id, other.id)
    conversation = Conversation(user_a_id=user_a_id, user_b_id=user_b_id)
    db.add(conversation)
    try:
        db.commit()
    except IntegrityError:
        # Both users started the conversation at the same moment: the unique pair wins.
        db.rollback()
        raise conflict from None
    db.refresh(conversation)
    return conversation, other


def list_conversations(db: Session, user_id: int) -> list[tuple[Conversation, str, str | None]]:
    """The user's conversations with the other username and the last message, newest first."""
    conversations = list(
        db.scalars(
            select(Conversation).where(
                or_(Conversation.user_a_id == user_id, Conversation.user_b_id == user_id)
            )
        )
    )
    if not conversations:
        return []

    other_ids = {other_user_id(c, user_id) for c in conversations}
    usernames = dict(db.execute(select(User.id, User.username).where(User.id.in_(other_ids))).all())

    last: dict[int, Message] = {}
    messages = db.scalars(
        select(Message)
        .where(Message.conversation_id.in_([c.id for c in conversations]))
        .order_by(Message.sent_at, Message.id)
    )
    for message in messages:
        last[message.conversation_id] = message

    def activity(conversation: Conversation) -> tuple:
        message = last.get(conversation.id)
        return (message.sent_at if message else conversation.created_at, conversation.id)

    conversations.sort(key=activity, reverse=True)
    return [
        (
            c,
            usernames[other_user_id(c, user_id)],
            last[c.id].text if c.id in last else None,
        )
        for c in conversations
    ]


def get_conversation_for_user(db: Session, *, conversation_id: int, user_id: int) -> Conversation:
    """A conversation that the user takes part in (404 if it does not exist, 403 otherwise)."""
    conversation = db.get(Conversation, conversation_id)
    if conversation is None:
        raise ProblemError(
            404, code="CONVERSATION_NOT_FOUND", detail="This conversation does not exist."
        )
    if user_id not in (conversation.user_a_id, conversation.user_b_id):
        raise ProblemError(
            403, code="FORBIDDEN", detail="You are not a participant of this conversation."
        )
    return conversation


def list_messages(db: Session, *, conversation_id: int, user_id: int) -> list[tuple[Message, str]]:
    """The messages of a conversation from oldest to newest, with the sender's username."""
    get_conversation_for_user(db, conversation_id=conversation_id, user_id=user_id)
    rows = db.execute(
        select(Message, User.username)
        .join(User, User.id == Message.sender_id)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sent_at, Message.id)
    ).all()
    return [(message, username) for message, username in rows]


def send_message(db: Session, *, conversation_id: int, sender: User, text: str) -> Message:
    """Send a message in a conversation that the sender takes part in (BR-11)."""
    get_conversation_for_user(db, conversation_id=conversation_id, user_id=sender.id)
    message = Message(conversation_id=conversation_id, sender_id=sender.id, text=text)
    db.add(message)
    db.commit()
    db.refresh(message)
    return message
