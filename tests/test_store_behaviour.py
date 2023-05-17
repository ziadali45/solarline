"""Store: transactions, savepoints, identifiers, bound parameters."""

import pathlib
import stat

import pytest

from solarline import schema
from solarline.errors import InputError
from solarline.store import Store, check_identifier


def test_identifier_allowlist() -> None:
    assert check_identifier("customer") == "customer"
    for bad in ("customer; DROP TABLE x", "a b", "1abc", "", "a-b"):
        with pytest.raises(InputError):
            check_identifier(bad)


def test_transaction_rolls_back(store: Store) -> None:
    with pytest.raises(RuntimeError):
        with store.transaction():
            store.execute(
                "INSERT INTO task (id, state, created_by, created_at, "
                "updated_at, title, due_on, priority) VALUES "
                "('t1', 'open', 'boss', 'now', 'now', 'T', '2027-01-01', 'low')"
            )
            raise RuntimeError("boom")
    assert store.fetch("task", "t1") is None


def test_nested_transaction_joins_outer(store: Store) -> None:
    with store.transaction():
        with store.transaction():
            store.execute(
                "INSERT INTO task (id, state, created_by, created_at, "
                "updated_at, title, due_on, priority) VALUES "
                "('t1', 'open', 'boss', 'now', 'now', 'T', '2027-01-01', 'low')"
            )
    assert store.fetch("task", "t1") is not None


def test_savepoint_rolls_back_one_row(store: Store) -> None:
    with store.transaction():
        store.execute(
            "INSERT INTO task (id, state, created_by, created_at, "
            "updated_at, title, due_on, priority) VALUES "
            "('t1', 'open', 'boss', 'now', 'now', 'T', '2027-01-01', 'low')"
        )
        with pytest.raises(RuntimeError):
            with store.savepoint("row2"):
                store.execute(
                    "INSERT INTO task (id, state, created_by, created_at, "
                    "updated_at, title, due_on, priority) VALUES "
                    "('t2', 'open', 'boss', 'now', 'now', 'T', '2027-01-01', 'low')"
                )
                raise RuntimeError("boom")
    assert store.fetch("task", "t1") is not None
    assert store.fetch("task", "t2") is None


def test_fetch_many_json_each(store: Store) -> None:
    with store.transaction():
        for index in range(5):
            store.execute(
                "INSERT INTO task (id, state, created_by, created_at, "
                "updated_at, title, due_on, priority) VALUES "
                "(?, 'open', 'boss', 'now', 'now', 'T', '2027-01-01', 'low')",
                (f"t{index}",),
            )
    rows = store.fetch_many("task", ["t1", "t3", "missing"])
    assert sorted(row["id"] for row in rows) == ["t1", "t3"]
    assert store.fetch_many("task", []) == []


def test_count_rows_with_and_without_state(store: Store) -> None:
    assert store.count_rows("task") == 0
    assert store.count_rows("task", "open") == 0
    assert store.table_exists("task") is True
    assert store.table_exists("no_such_table") is False


def test_database_file_permissions(tmp_path: pathlib.Path) -> None:
    path = tmp_path / "perm.db"
    instance = Store(path)
    schema.migrate(instance)
    instance.close()
    mode = stat.S_IMODE(path.stat().st_mode)
    assert mode == 0o600
