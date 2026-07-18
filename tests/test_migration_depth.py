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


def test_latest_migration_version() -> None:
    version, statements = migrations.MIGRATIONS[-1]
    assert version == 116
    assert any("CREATE TABLE" in s for s in statements)


def test_entity_tables_spec_matches_literal_ddl() -> None:
    from solarline.migrations_core import entity_table, entity_tables

    literal = entity_table(
        "hedgerow_planting",
        "site_id TEXT NOT NULL REFERENCES site(id),\n        "
        "length_m INTEGER NOT NULL,\n        "
        "planted_on TEXT NOT NULL,\n        ",
    )
    (compact,) = entity_tables("hedgerow_planting site_id>site length_m:i planted_on:t")
    assert compact == literal


def test_entity_tables_refuses_unknown_column_kind() -> None:
    import pytest

    from solarline.migrations_core import entity_tables

    with pytest.raises(ValueError, match="unknown column spec"):
        entity_tables("widget size:float")


def test_entity_tables_nullable_kinds() -> None:
    from solarline.migrations_core import entity_table, entity_tables

    assert entity_tables("thing name:t? count:i?")[0] == entity_table(
        "thing", "name TEXT,\n        count INTEGER,\n        "
    )


def test_entity_tables_nullable_reference() -> None:
    from solarline.migrations_core import entity_table, entity_tables

    assert entity_tables("thing owner_id>?owner")[0] == entity_table(
        "thing", "owner_id TEXT REFERENCES owner(id),\n        "
    )


def test_entity_tables_comma_trailing() -> None:
    from solarline.migrations_core import entity_table, entity_tables

    assert entity_tables("thing name:t ~")[0] == entity_table("thing", "name TEXT NOT NULL,")
