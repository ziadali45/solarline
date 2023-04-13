"""Store transaction, savepoint and identifier discipline."""

import pytest

from solarline.errors import InputError
from solarline.store import Store, check_identifier


def test_identifier_allowlist() -> None:
    assert check_identifier("meter_reading") == "meter_reading"
    for bad in ("Meter", "a; DROP TABLE x", "a-b", "1abc", ""):
        with pytest.raises(InputError):
            check_identifier(bad)


def test_transaction_rolls_back_on_error(store: Store) -> None:
    with pytest.raises(RuntimeError):
        with store.transaction():
            store.insert_row(
                "audit_log",
                {
                    "at": "2027-01-01T00:00:00+00:00",
                    "actor": "boss",
                    "entity": "customer",
                    "record_id": "acme",
                    "action": "create",
                    "detail": "{}",
                },
            )
            raise RuntimeError("boom")
    assert store.count_rows("audit_log") == 0


def test_nested_transaction_joins_outer(store: Store) -> None:
    with store.transaction():
        with store.transaction():
            store.insert_row(
                "audit_log",
                {
                    "at": "2027-01-01T00:00:00+00:00",
                    "actor": "boss",
                    "entity": "customer",
                    "record_id": "acme",
                    "action": "create",
                    "detail": "{}",
                },
            )
    assert store.count_rows("audit_log") == 1


def test_savepoint_isolates_row(store: Store) -> None:
    with store.transaction():
        store.insert_row(
            "audit_log",
            {
                "at": "2027-01-01T00:00:00+00:00",
                "actor": "boss",
                "entity": "customer",
                "record_id": "good",
                "action": "create",
                "detail": "{}",
            },
        )
        with pytest.raises(RuntimeError):
            with store.savepoint("row_1"):
                store.insert_row(
                    "audit_log",
                    {
                        "at": "2027-01-01T00:00:00+00:00",
                        "actor": "boss",
                        "entity": "customer",
                        "record_id": "bad",
                        "action": "create",
                        "detail": "{}",
                    },
                )
                raise RuntimeError("bad row")
    rows = store.query("SELECT record_id FROM audit_log")
    assert [r["record_id"] for r in rows] == ["good"]


def test_fetch_many_json_in_list(store: Store) -> None:
    for record_id in ("a", "b", "c"):
        store.insert_row(
            "audit_log",
            {
                "at": "2027-01-01T00:00:00+00:00",
                "actor": "boss",
                "entity": "customer",
                "record_id": record_id,
                "action": "create",
                "detail": "{}",
            },
        )
    rows = store.query(
        "SELECT record_id FROM audit_log WHERE record_id IN (SELECT value FROM json_each(?))",
        ('["a", "c"]',),
    )
    assert sorted(r["record_id"] for r in rows) == ["a", "c"]
    assert store.fetch_many("audit_log", []) == []
