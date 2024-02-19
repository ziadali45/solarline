"""Terminal-state guard: finished records are frozen, descriptive stay editable."""

import pytest

from solarline.catalog import build_catalog
from solarline.declarations import Entity, text
from solarline.engine import Engine
from solarline.errors import RefusalError
from tests.conftest import seed_payload


def test_terminal_states_derived_from_declared_lifecycle() -> None:
    catalog = build_catalog()
    invoice = catalog.get("invoice")
    assert "paid" in invoice.terminal_states
    assert "void" in invoice.terminal_states
    assert invoice.initial_state not in invoice.terminal_states


def test_descriptive_entity_has_no_terminal_states() -> None:
    descriptive = Entity(name="note", fields=(text("body"),), states=("open", "closed"))
    assert descriptive.terminal_states == ()
    assert not descriptive.is_terminal("closed")


def test_update_refused_in_terminal_state(seeded_engine: Engine) -> None:
    seeded_engine.create(
        "invoice",
        "inv1",
        seed_payload("invoice", customer_id="acme", number="INV-1"),
        "boss",
    )
    seeded_engine.transition("invoice", "inv1", "void", "boss")
    with pytest.raises(RefusalError) as caught:
        seeded_engine.update("invoice", "inv1", {"due_on": "2027-04-01"}, "boss")
    assert caught.value.code == "terminal_state"
    assert caught.value.exit_code == 1
    assert seeded_engine.show("invoice", "inv1", "boss")["due_on"] == "2027-03-14"


def test_update_allowed_before_terminal_state(seeded_engine: Engine) -> None:
    seeded_engine.create(
        "invoice",
        "inv1",
        seed_payload("invoice", customer_id="acme", number="INV-1"),
        "boss",
    )
    row = seeded_engine.update("invoice", "inv1", {"due_on": "2027-04-01"}, "boss")
    assert row["due_on"] == "2027-04-01"
