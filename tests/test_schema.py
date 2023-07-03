"""Schema guards: migrations contiguous, columns match declarations."""

from solarline import schema
from solarline.catalog import build_catalog
from solarline.store import Store


def test_migrations_contiguous_and_applied(store: Store) -> None:
    versions = [version for version, _ in schema.MIGRATIONS]
    assert versions == list(range(1, len(versions) + 1))
    assert schema.schema_version(store) == schema.latest_version()
    assert schema.migrate(store) == schema.latest_version()


def test_table_columns_match_declarations(store: Store) -> None:
    for entity in build_catalog().entities():
        rows = store.query(f"PRAGMA table_info({entity.table})")
        actual = tuple(str(row["name"]) for row in rows)
        assert actual == entity.columns(), entity.name


def test_audit_table_shape(store: Store) -> None:
    rows = store.query("PRAGMA table_info(audit_log)")
    names = [str(row["name"]) for row in rows]
    assert names == ["seq", "at", "actor", "entity", "record_id", "action", "detail"]


def test_database_file_owner_only(store: Store) -> None:
    import os
    import stat

    assert stat.S_IMODE(os.stat(store.path).st_mode) == 0o600
