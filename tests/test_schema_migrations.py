"""Migrations: contiguous, idempotent, version tracked."""

import pathlib

import pytest

from solarline import schema
from solarline.errors import InputError
from solarline.migrations import MIGRATIONS
from solarline.store import Store


def test_versions_contiguous_from_one() -> None:
    versions = [version for version, _ in MIGRATIONS]
    assert versions == list(range(1, len(versions) + 1))
    assert schema.latest_version() == versions[-1]


def test_check_contiguous_refuses_gap() -> None:
    with pytest.raises(InputError):
        schema.check_contiguous([(1, []), (3, [])])
    schema.check_contiguous([(1, []), (2, [])])


def test_migrate_idempotent(tmp_path: pathlib.Path) -> None:
    store = Store(tmp_path / "m.db")
    try:
        first = schema.migrate(store)
        second = schema.migrate(store)
        assert first == second == schema.latest_version()
        assert schema.schema_version(store) == first
    finally:
        store.close()


def test_every_migration_has_statements() -> None:
    for version, statements in MIGRATIONS:
        assert statements, version
        for statement in statements:
            assert statement.strip(), version
