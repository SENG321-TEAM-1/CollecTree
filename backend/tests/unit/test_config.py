import pytest

from app.core.config import Settings

pytestmark = pytest.mark.unit


def test_settings_are_read_from_environment_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATABASE_URL", "postgresql+psycopg://u:p@db:5432/x")
    monkeypatch.setenv("JWT_EXPIRE_MINUTES", "15")
    monkeypatch.setenv("PRICE_PROVIDER", "ebay")

    settings = Settings(_env_file=None)

    assert settings.database_url == "postgresql+psycopg://u:p@db:5432/x"
    assert settings.jwt_expire_minutes == 15
    assert settings.price_provider == "ebay"


def test_unknown_price_provider_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PRICE_PROVIDER", "amazon")

    with pytest.raises(ValueError):
        Settings(_env_file=None)
