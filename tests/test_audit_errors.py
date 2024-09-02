"""Audit actor rules, history filters, typed error exit codes."""

import pytest

from solarline import audit, errors
from solarline.engine import Engine
from solarline.store import Store


def test_require_actor() -> None:
    assert audit.require_actor(" boss ") == "boss"
    for bad in (None, "", "   "):
        with pytest.raises(errors.InputError) as caught:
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
    assert errors.InputError("x", "y").exit_code == 2
    assert errors.DomainError("x", "y").exit_code == 2
    assert errors.RefusalError("x", "y").exit_code == 1
    assert errors.NotFoundError("x", "y").exit_code == 1
    assert errors.ConflictError("x", "y").exit_code == 1
    assert errors.PermissionDeniedError("x", "y").exit_code == 1


def test_error_factories() -> None:
    assert errors.bad_value("f", "bad").code == "bad_value"
    assert errors.missing_field("f").code == "missing_field"
    assert errors.unknown_field("f").code == "unknown_field"
    error = errors.not_found("customer", "acme")
    assert error.code == "not_found"
    assert "acme" in error.message
