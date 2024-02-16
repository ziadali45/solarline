"""Monotonic id sequences: allocation, rollback and refusal."""

import pytest

from solarline import transfer
from solarline.engine import Engine
from solarline.errors import InputError
from solarline.store import Store
from tests.conftest import seed_payload


def test_sequence_allocates_monotonically(store: Store) -> None:
    with store.transaction():
        assert store.next_sequence("probe") == 1
        assert store.next_sequence("probe") == 2
        assert store.next_sequence("other") == 1
    with store.transaction():
        assert store.next_sequence("probe") == 3


def test_sequence_rolls_back_with_transaction(store: Store) -> None:
    with pytest.raises(RuntimeError), store.transaction():
        assert store.next_sequence("probe") == 1
        raise RuntimeError("abort")
    with store.transaction():
        assert store.next_sequence("probe") == 1


def test_sequence_refuses_outside_transaction(store: Store) -> None:
    with pytest.raises(InputError) as caught:
        store.next_sequence("probe")
    assert caught.value.code == "bad_value"
    assert caught.value.exit_code == 2


def test_sequence_refuses_unsafe_name(store: Store) -> None:
    with store.transaction(), pytest.raises(InputError) as caught:
        store.next_sequence("probe; DROP TABLE staff")
    assert caught.value.code == "bad_identifier"


def test_import_run_ids_never_reuse_after_deletion(seeded_engine: Engine) -> None:
    record = {
        "id": "firstco",
        **seed_payload("customer", email="first@example.com", credit_limit_cents="5000000"),
    }
    first = transfer.import_records(seeded_engine, "customer", [record], "boss")
    assert first["run_id"] == "import-customer-1"
    seeded_engine.store.execute("DELETE FROM import_run WHERE id = ?", (first["run_id"],))
    second_record = {
        "id": "secondco",
        **seed_payload("customer", email="second@example.com", credit_limit_cents="5000000"),
    }
    second = transfer.import_records(seeded_engine, "customer", [second_record], "boss")
    assert second["run_id"] == "import-customer-2"
