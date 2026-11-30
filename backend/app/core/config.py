"""Settings read from environment variables (.env.example, docs/architecture/deployment.md)."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://collectree:change-me@localhost:5432/collectree"

    jwt_secret: str = "change-me"
    jwt_expire_minutes: int = 60

    price_provider: Literal["seed", "ebay"] = "seed"
    ebay_environment: Literal["sandbox", "production"] = "sandbox"
    ebay_client_id: str = ""
    ebay_client_secret: str = ""

    tcmb_rates_url: str = "https://www.tcmb.gov.tr/kurlar/today.xml"


@lru_cache
def get_settings() -> Settings:
    return Settings()
