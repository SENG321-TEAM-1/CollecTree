import pytest

from app.core import db

pytestmark = pytest.mark.unit


class _FakeSession:
    def __init__(self) -> None:
        self.calls: list[str] = []

    def commit(self) -> None:
        self.calls.append("commit")

    def rollback(self) -> None:
        self.calls.append("rollback")

    def close(self) -> None:
        self.calls.append("close")


@pytest.fixture
def session(monkeypatch: pytest.MonkeyPatch) -> _FakeSession:
    fake = _FakeSession()
    monkeypatch.setattr(db, "get_session_factory", lambda: lambda: fake)
    return fake


def test_session_is_committed_and_closed_after_a_successful_request(session: _FakeSession) -> None:
    dependency = db.get_db()
    assert next(dependency) is session

    with pytest.raises(StopIteration):
        next(dependency)

    assert session.calls == ["commit", "close"]


def test_session_is_rolled_back_and_closed_when_the_request_fails(session: _FakeSession) -> None:
    dependency = db.get_db()
    next(dependency)

    with pytest.raises(RuntimeError):
        dependency.throw(RuntimeError("request failed"))

    assert session.calls == ["rollback", "close"]


def test_engine_uses_the_configured_database_url() -> None:
    db.get_engine.cache_clear()
    db.get_session_factory.cache_clear()
    try:
        engine = db.get_engine()
        assert engine.url.drivername == "postgresql+psycopg"
        assert db.get_session_factory().kw["bind"] is engine
    finally:
        db.get_engine.cache_clear()
        db.get_session_factory.cache_clear()
