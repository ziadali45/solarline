"""Backup/restore: seats, integrity, permissions, audit."""

import pathlib
import stat
import sys

import pytest

from solarline import backup, errors, observability
from solarline.engine import Engine
from solarline.store import Store
from tests.conftest import assert_input_error, create


def test_backup_create_and_restore_round_trip(
    seeded_engine: Engine, store: Store, tmp_path: pathlib.Path
) -> None:
    dest = tmp_path / "snap.db"
    result = backup.create_backup(store, str(dest), "boss")
    assert result["bytes"] > 0
    if sys.platform != "win32":
        assert stat.S_IMODE(dest.stat().st_mode) == 0o600
    create(
        seeded_engine,
        "task",
        "t1",
        title="After",
        due_on="2027-02-01",
        priority="low",
    )
    backup.restore_backup(store, str(dest), "boss")
    reopened = Store(store.path)
    try:
        assert reopened.fetch("task", "t1") is None
        assert reopened.fetch("customer", "acme") is not None
    finally:
        reopened.close()


def test_backup_refuses_live_database(store: Store) -> None:
    with assert_input_error():
        backup.create_backup(store, str(store.path), "boss")
    with assert_input_error():
        backup.restore_backup(store, str(store.path), "boss")


def test_restore_missing_and_corrupt(
    seeded_engine: Engine, store: Store, tmp_path: pathlib.Path
) -> None:
    with assert_input_error():
        backup.restore_backup(store, str(tmp_path / "no.db"), "boss")
    corrupt = tmp_path / "corrupt.db"
    corrupt.write_bytes(b"not a database at all")
    with pytest.raises(errors.RefusalError):
        backup.restore_backup(store, str(corrupt), "boss")


def test_viewer_cannot_backup_or_restore(
    seeded_engine: Engine, store: Store, tmp_path: pathlib.Path
) -> None:
    create(
        seeded_engine,
        "staff",
        "vera",
        full_name="Vera",
        role="viewer",
        email="vera@example.com",
    )
    dest = tmp_path / "snap.db"
    backup.create_backup(store, str(dest), "boss")
    with pytest.raises(errors.PermissionDeniedError):
        backup.create_backup(store, str(tmp_path / "v.db"), "vera")
    with pytest.raises(errors.PermissionDeniedError):
        backup.restore_backup(store, str(dest), "vera")


def test_health_reports_schema(store: Store) -> None:
    result = observability.health(store)
    assert result["status"] == "ok"
    assert result["schema_version"] == result["latest_schema_version"]
    assert result["version"]


def test_restore_leaves_caller_store_usable(store: Store, tmp_path: pathlib.Path) -> None:
    dest = tmp_path / "snap.db"
    backup.create_backup(store, str(dest), "boss")
    backup.restore_backup(store, str(dest), "boss")
    row = store.query_one("SELECT 1 AS n")
    assert row is not None and row["n"] == 1
