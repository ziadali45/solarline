"""Migration depth: contiguous versions and foreign keys."""

from solarline import migrations
from solarline.store import Store


def test_migration_versions_contiguous() -> None:
    versions = [version for version, _stmts in migrations.MIGRATIONS]
    assert versions == list(range(1, len(versions) + 1))


def test_every_migration_has_statements() -> None:
    for version, statements in migrations.MIGRATIONS:
        assert statements, version
        for statement in statements:
            assert statement.strip(), version


def test_schema_version_matches_migrations(store: Store) -> None:
    row = store.query("PRAGMA user_version")[0]
    assert next(iter(row.values())) == len(migrations.MIGRATIONS)


def test_round7_tables_have_foreign_keys(store: Store) -> None:
    for table in ("lightning_protection", "earthing_test", "surge_device"):
        rows = store.query(f"PRAGMA foreign_key_list({table})")
        assert rows, table


def test_latest_migration_is_protection() -> None:
    version, statements = migrations.MIGRATIONS[-1]
    assert version == 44
    assert any("lightning_protection" in s for s in statements)
