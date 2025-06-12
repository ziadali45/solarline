"""Data-declared uniqueness invariants bind create and update."""

import pytest

from solarline import errors
from solarline.engine import Catalog, Engine
from tests.conftest import make_easement, make_tool_asset, make_vehicle


def test_unique_hook_rejects_unknown_field(seeded_engine: Engine) -> None:
    catalog: Catalog = seeded_engine.catalog
    with pytest.raises(ValueError, match="no field"):
        catalog.unique_hook("vehicle", ("nope",), None, "x", "y {id}")


def test_unique_hook_rejects_unknown_state(seeded_engine: Engine) -> None:
    catalog: Catalog = seeded_engine.catalog
    with pytest.raises(ValueError, match="no state"):
        catalog.unique_hook("vehicle", ("registration",), ("flying",), "x", "y {id}")


def test_unique_invariant_binds_update(seeded_engine: Engine) -> None:
    make_easement(seeded_engine)
    make_easement(seeded_engine, "ease2", beneficiary="WaterCo")
    with pytest.raises(errors.RefusalError) as caught:
        seeded_engine.update("easement", "ease2", {"beneficiary": "GridCo"}, "boss")
    assert caught.value.code == "duplicate_easement"


def test_unique_invariant_ignores_retired(seeded_engine: Engine) -> None:
    make_tool_asset(seeded_engine)
    seeded_engine.transition("tool_asset", "tool1", "retired", "boss")
    replacement = make_tool_asset(seeded_engine, "tool2")
    assert replacement["serial"] == "TW-2214"


def test_unique_message_names_clash(seeded_engine: Engine) -> None:
    make_vehicle(seeded_engine)
    with pytest.raises(errors.RefusalError) as caught:
        make_vehicle(seeded_engine, "van2")
    assert "van1" in str(caught.value)
