import pytest
from alembic.autogenerate import compare_metadata
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import Engine, inspect

import app.models  # noqa: F401
from alembic import command
from app.core.db import Base

pytestmark = pytest.mark.db

TABLES = {
    "users",
    "diecast_models",
    "collection_items",
    "price_snapshots",
    "exchange_rates",
    "conversations",
    "messages",
    "offers",
    "offer_items",
}


def test_upgrade_creates_every_table(migrated_db: Engine) -> None:
    assert set(inspect(migrated_db).get_table_names()) == TABLES | {"alembic_version"}


def test_migration_matches_the_models(migrated_db: Engine) -> None:
    with migrated_db.connect() as connection:
        differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)

    assert differences == []


def test_downgrade_removes_every_table(migrated_db: Engine, alembic_config: Config) -> None:
    command.downgrade(alembic_config, "base")

    assert set(inspect(migrated_db).get_table_names()) == {"alembic_version"}
