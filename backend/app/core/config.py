"""Settings read from environment variables (.env.example, docs/architecture/deployment.md)."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/app/core/config.py -> repository root
_REPO_ROOT = Path(__file__).resolve().parents[3]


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

    # The daily price job runs after TCMB publishes the rate of the day (in the afternoon).
    price_job_enabled: bool = True
    price_job_hour: int = Field(default=16, ge=0, le=23)
    price_job_timezone: str = "Europe/Istanbul"

    seed_catalog_path: str = str(_REPO_ROOT / "data" / "seed" / "catalog.csv")


@lru_cache
def get_settings() -> Settings:
    return Settings()
