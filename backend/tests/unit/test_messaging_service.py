"""The messaging rules (BR-11, BR-12) of app.messaging.service on SQLite."""

from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import app.models  # noqa: F401
from app.auth.models import User
from app.core.db import Base
from app.core.errors import ProblemError
from app.messaging import service
from app.messaging.models import Conversation

pytestmark = pytest.mark.unit


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def users(db: Session) -> dict[str, User]:
    people = {
        name: User(username=name, email=f"{name}@example.com", password_hash="x")
        for name in ("elif", "ata", "kemal")
    }
    db.add_all(people.values())
    db.commit()
    return people


def test_the_smaller_user_id_is_always_user_a(db: Session, users: dict[str, User]) -> None:
    conversation, other = service.start_conversation(db, user=users["ata"], username="elif")

    assert other.username == "elif"
    assert conversation.user_a_id == min(users["ata"].id, users["elif"].id)
    assert conversation.user_b_id == max(users["ata"].id, users["elif"].id)


def test_a_second_conversation_between_the_same_users_is_a_conflict(
    db: Session, users: dict[str, User]
) -> None:
    service.start_conversation(db, user=users["elif"], username="ata")

    with pytest.raises(ProblemError) as error:
        service.start_conversation(db, user=users["ata"], username="elif")

    assert error.value.status == 409
    assert error.value.code == "CONVERSATION_EXISTS"


def test_a_conversation_with_oneself_is_invalid(db: Session, users: dict[str, User]) -> None:
    with pytest.raises(ProblemError) as error:
        service.start_conversation(db, user=users["elif"], username="elif")

    assert error.value.status == 400


def test_an_unknown_username_is_not_found(db: Session, users: dict[str, User]) -> None:
    with pytest.raises(ProblemError) as error:
        service.start_conversation(db, user=users["elif"], username="nobody")

    assert error.value.status == 404


def test_only_the_two_users_can_send_messages(db: Session, users: dict[str, User]) -> None:
    conversation, _ = service.start_conversation(db, user=users["elif"], username="ata")

    with pytest.raises(ProblemError) as error:
        service.send_message(db, conversation_id=conversation.id, sender=users["kemal"], text="hi")

    assert error.value.status == 403


def test_a_missing_conversation_is_not_found(db: Session, users: dict[str, User]) -> None:
    with pytest.raises(ProblemError) as error:
        service.list_messages(db, conversation_id=999, user_id=users["elif"].id)

    assert error.value.status == 404


def test_conversations_show_the_other_user_and_the_last_message(
    db: Session, users: dict[str, User]
) -> None:
    first, _ = service.start_conversation(db, user=users["elif"], username="ata")
    second, _ = service.start_conversation(db, user=users["elif"], username="kemal")
    service.send_message(db, conversation_id=first.id, sender=users["elif"], text="Hello")
    service.send_message(db, conversation_id=first.id, sender=users["ata"], text="Hi there")

    rows = service.list_conversations(db, users["elif"].id)

    by_id = {conversation.id: (other, last) for conversation, other, last in rows}
    assert by_id[first.id] == ("ata", "Hi there")
    assert by_id[second.id] == ("kemal", None)


def test_a_user_without_conversations_gets_an_empty_list(
    db: Session, users: dict[str, User]
) -> None:
    assert service.list_conversations(db, users["kemal"].id) == []


def test_other_user_id(users: dict[str, User]) -> None:
    conversation = Conversation(user_a_id=1, user_b_id=2)

    assert service.other_user_id(conversation, 1) == 2
    assert service.other_user_id(conversation, 2) == 1
