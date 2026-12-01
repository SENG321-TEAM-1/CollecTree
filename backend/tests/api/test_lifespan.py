"""The API starts the daily price job on start-up and stops it on shutdown."""

import pytest
from fastapi.testclient import TestClient

from app import main
from app.core.config import Settings

pytestmark = pytest.mark.api


class _FakeScheduler:
    def __init__(self) -> None:
        self.events: list[str] = []

    def start(self) -> None:
        self.events.append("start")

    def shutdown(self, wait: bool) -> None:
        self.events.append(f"shutdown(wait={wait})")


@pytest.mark.parametrize(
    ("enabled", "events"), [(True, ["start", "shutdown(wait=False)"]), (False, [])]
)
def test_price_job_follows_the_setting(
    monkeypatch: pytest.MonkeyPatch, enabled: bool, events: list[str]
) -> None:
    scheduler = _FakeScheduler()
    monkeypatch.setattr(
        main, "get_settings", lambda: Settings(_env_file=None, price_job_enabled=enabled)
    )
    monkeypatch.setattr(main, "create_scheduler", lambda _: scheduler)

    with TestClient(main.create_app()):
        pass

    assert scheduler.events == events
