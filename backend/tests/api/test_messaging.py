"""API tests of /conversations and /conversations/{conversationId}/messages (US-05, #72).

Each test is named after the acceptance criterion of US-05 (#8) that it checks.
"""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.models import User
from app.core.security import create_access_token
from app.messaging.models import Message

pytestmark = pytest.mark.api

BASE = "/api/v1/conversations"


@pytest.fixture
def people(db_session: Session) -> dict[str, dict[str, str]]:
    """Three collectors and their Authorization headers."""
    users = [
        User(username=name, email=f"{name}@example.com", password_hash="x")
        for name in ("elif", "ata", "kemal")
    ]
    db_session.add_all(users)
    db_session.commit()
    return {u.username: {"Authorization": f"Bearer {create_access_token(u.id)}"} for u in users}


def _start(client: TestClient, headers: dict[str, str], username: str) -> int:
    response = client.post(BASE, json={"username": username}, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()["id"]


def test_starting_a_conversation_needs_a_login(client: TestClient, people: dict) -> None:
    response = client.post(BASE, json={"username": "ata"})

    assert response.status_code == 401


def test_a_user_starts_a_conversation_with_a_collector(client: TestClient, people: dict) -> None:
    response = client.post(BASE, json={"username": "ata"}, headers=people["elif"])

    assert response.status_code == 201
    body = response.json()
    assert body["otherUser"] == "ata"
    assert isinstance(body["id"], int)
    inbox = client.get(BASE, headers=people["ata"]).json()
    assert inbox == [{"id": body["id"], "otherUser": "elif"}]  # no lastMessage yet


def test_an_unknown_collector_is_not_found(client: TestClient, people: dict) -> None:
    response = client.post(BASE, json={"username": "nobody"}, headers=people["elif"])

    assert response.status_code == 404
    assert response.json()["code"] == "USER_NOT_FOUND"


def test_an_existing_conversation_is_a_conflict_from_either_side(
    client: TestClient, people: dict
) -> None:
    _start(client, people["elif"], "ata")

    again = client.post(BASE, json={"username": "ata"}, headers=people["elif"])
    other_side = client.post(BASE, json={"username": "elif"}, headers=people["ata"])

    assert again.status_code == 409
    assert other_side.status_code == 409
    assert again.json()["code"] == "CONVERSATION_EXISTS"


def test_a_user_cannot_start_a_conversation_with_themselves(
    client: TestClient, people: dict
) -> None:
    response = client.post(BASE, json={"username": "elif"}, headers=people["elif"])

    assert response.status_code == 400


def test_a_user_sends_a_text_message(client: TestClient, people: dict) -> None:
    conversation_id = _start(client, people["elif"], "ata")

    response = client.post(
        f"{BASE}/{conversation_id}/messages",
        json={"text": "  Is your R34 still open for trade?  "},
        headers=people["elif"],
    )

    assert response.status_code == 201
    body = response.json()
    assert body["sender"] == "elif"
    assert body["text"] == "Is your R34 still open for trade?"
    assert "sentAt" in body


@pytest.mark.parametrize("text", ["", "   "])
def test_an_empty_message_cannot_be_sent(client: TestClient, people: dict, text: str) -> None:
    conversation_id = _start(client, people["elif"], "ata")

    response = client.post(
        f"{BASE}/{conversation_id}/messages", json={"text": text}, headers=people["elif"]
    )

    assert response.status_code == 400


def test_a_message_longer_than_1000_characters_is_rejected(
    client: TestClient, people: dict
) -> None:
    conversation_id = _start(client, people["elif"], "ata")

    response = client.post(
        f"{BASE}/{conversation_id}/messages", json={"text": "a" * 1001}, headers=people["elif"]
    )

    assert response.status_code == 400


def test_the_inbox_lists_conversations_and_messages_from_oldest_to_newest(
    client: TestClient, people: dict
) -> None:
    conversation_id = _start(client, people["elif"], "ata")
    for headers, text in (
        (people["elif"], "Hello"),
        (people["ata"], "Hi"),
        (people["elif"], "Deal?"),
    ):
        client.post(f"{BASE}/{conversation_id}/messages", json={"text": text}, headers=headers)

    inbox = client.get(BASE, headers=people["ata"])
    messages = client.get(f"{BASE}/{conversation_id}/messages", headers=people["ata"])

    assert inbox.status_code == 200
    assert inbox.json() == [{"id": conversation_id, "otherUser": "elif", "lastMessage": "Deal?"}]
    assert messages.status_code == 200
    assert [(m["sender"], m["text"]) for m in messages.json()] == [
        ("elif", "Hello"),
        ("ata", "Hi"),
        ("elif", "Deal?"),
    ]


def test_the_inbox_needs_a_login(client: TestClient) -> None:
    assert client.get(BASE).status_code == 401


def test_other_users_cannot_read_or_write_a_conversation(client: TestClient, people: dict) -> None:
    conversation_id = _start(client, people["elif"], "ata")
    url = f"{BASE}/{conversation_id}/messages"

    read = client.get(url, headers=people["kemal"])
    write = client.post(url, json={"text": "Hi"}, headers=people["kemal"])

    assert read.status_code == 403
    assert write.status_code == 403
    assert client.get(BASE, headers=people["kemal"]).json() == []


def test_a_missing_conversation_is_not_found(client: TestClient, people: dict) -> None:
    url = f"{BASE}/999/messages"

    assert client.get(url, headers=people["elif"]).status_code == 404
    assert client.post(url, json={"text": "Hi"}, headers=people["elif"]).status_code == 404


# ---------------------------------------------------------------- US-05.T (#85)


def test_reading_and_sending_messages_need_a_login(client: TestClient, people: dict) -> None:
    conversation_id = _start(client, people["elif"], "ata")
    url = f"{BASE}/{conversation_id}/messages"

    assert client.get(url).status_code == 401
    assert client.post(url, json={"text": "Hi"}).status_code == 401


@pytest.mark.parametrize("body", [{}, {"username": ""}])
def test_starting_a_conversation_needs_a_username(
    client: TestClient, people: dict, body: dict
) -> None:
    response = client.post(BASE, json=body, headers=people["elif"])

    assert response.status_code == 400


def test_the_inbox_shows_the_conversation_with_the_latest_message_first(
    client: TestClient, people: dict, db_session: Session
) -> None:
    with_ata = _start(client, people["elif"], "ata")
    with_kemal = _start(client, people["elif"], "kemal")
    elif_id = db_session.scalar(select(User.id).where(User.username == "elif"))
    # Fixed times, because SQLite stores the server time only to the second.
    db_session.add_all(
        [
            Message(
                conversation_id=with_kemal,
                sender_id=elif_id,
                text="Older",
                sent_at=datetime(2020, 1, 1, 10, 0),
            ),
            Message(
                conversation_id=with_ata,
                sender_id=elif_id,
                text="Newer",
                sent_at=datetime(2020, 1, 1, 11, 0),
            ),
        ]
    )
    db_session.commit()

    inbox = client.get(BASE, headers=people["elif"]).json()
    assert [(c["otherUser"], c["lastMessage"]) for c in inbox] == [
        ("ata", "Newer"),
        ("kemal", "Older"),
    ]

    client.post(f"{BASE}/{with_kemal}/messages", json={"text": "Now"}, headers=people["kemal"])

    inbox = client.get(BASE, headers=people["elif"]).json()
    assert [(c["otherUser"], c["lastMessage"]) for c in inbox] == [
        ("kemal", "Now"),
        ("ata", "Newer"),
    ]
