"""Audit actor rules, history filters, typed error exit codes."""

import pytest

from solarline import audit
from solarline.engine import Engine
from solarline.errors import (
    ConflictError,
    DomainError,
    InputError,
    NotFoundError,
    PermissionDeniedError,
    RefusalError,
    bad_value,
    missing_field,
    not_found,
    unknown_field,
)
from solarline.store import Store


def test_require_actor() -> None:
    assert audit.require_actor(" boss ") == "boss"
    for bad in (None, "", "   "):
        with pytest.raises(InputError) as caught:
            audit.require_actor(bad)
        assert caught.value.code == "missing_actor"


def test_history_filters(seeded_engine: Engine, store: Store) -> None:
    seeded_engine.transition("customer", "acme", "active", "boss")
    all_rows = audit.history(store, None, None, 50)
    assert len(all_rows) >= 3
    customer_rows = audit.history(store, "customer", None, 50)
    assert all(row["entity"] == "customer" for row in customer_rows)
    one = audit.history(store, "customer", "acme", 1)
    assert len(one) == 1
    assert one[0]["action"] == "transition"
    assert isinstance(one[0]["detail"], dict)


def test_error_exit_codes() -> None:
    assert InputError("x", "y").exit_code == 2
    assert DomainError("x", "y").exit_code == 2
    assert RefusalError("x", "y").exit_code == 1
    assert NotFoundError("x", "y").exit_code == 1
    assert ConflictError("x", "y").exit_code == 1
    assert PermissionDeniedError("x", "y").exit_code == 1


def test_error_factories() -> None:
    assert bad_value("f", "bad").code == "bad_value"
    assert missing_field("f").code == "missing_field"
    assert unknown_field("f").code == "unknown_field"
    error = not_found("customer", "acme")
    assert error.code == "not_found"
    assert "acme" in error.message
