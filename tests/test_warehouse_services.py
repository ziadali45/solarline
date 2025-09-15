"""Warehouse and stores workflow gates assert outcomes."""

import pytest

from solarline import errors, services_warehouse
from solarline.engine import Engine
from tests.conftest import (
    make_cycle_count,
    make_goods_issue,
    make_pallet_record,
    make_warehouse_location,
)


def test_mark_location_full_gate(seeded_engine: Engine) -> None:
    make_warehouse_location(seeded_engine, "r8warehouse1bad", used_pallets="9")
    with pytest.raises(errors.RefusalError) as caught:
        services_warehouse.mark_location_full(seeded_engine, "r8warehouse1bad", "boss")
    assert caught.value.code == "location_not_full"
    make_warehouse_location(seeded_engine, "r8warehouse1", code="A-01-01-2")
    done = services_warehouse.mark_location_full(seeded_engine, "r8warehouse1", "boss")
    assert done["state"] == "full"


def test_reconcile_cycle_count_gate(seeded_engine: Engine) -> None:
    make_cycle_count(seeded_engine, "r8warehouse2bad", counted_units="131")
    seeded_engine.transition("cycle_count", "r8warehouse2bad", "counted", "boss")
    with pytest.raises(errors.RefusalError) as caught:
        services_warehouse.reconcile_cycle_count(seeded_engine, "r8warehouse2bad", "boss")
    assert caught.value.code == "cycle_count_variance"
    make_cycle_count(seeded_engine, "r8warehouse2", location_code="A-01-01-2")
    seeded_engine.transition("cycle_count", "r8warehouse2", "counted", "boss")
    done = services_warehouse.reconcile_cycle_count(seeded_engine, "r8warehouse2", "boss")
    assert done["state"] == "reconciled"


def test_pick_pallet_gate(seeded_engine: Engine) -> None:
    make_pallet_record(seeded_engine, "r8warehouse3bad", weight_kg="1400")
    with pytest.raises(errors.RefusalError) as caught:
        services_warehouse.pick_pallet(seeded_engine, "r8warehouse3bad", "boss")
    assert caught.value.code == "pallet_overweight"
    make_pallet_record(seeded_engine, "r8warehouse3", pallet_ref="PAL-001-2")
    done = services_warehouse.pick_pallet(seeded_engine, "r8warehouse3", "boss")
    assert done["state"] == "picked"


def test_issue_goods_gate(seeded_engine: Engine) -> None:
    make_goods_issue(seeded_engine, "r8warehouse4bad", quantity="90")
    with pytest.raises(errors.RefusalError) as caught:
        services_warehouse.issue_goods(seeded_engine, "r8warehouse4bad", "boss")
    assert caught.value.code == "goods_over_stock"
    make_goods_issue(seeded_engine, "r8warehouse4", part_ref="MC4-SET-2")
    done = services_warehouse.issue_goods(seeded_engine, "r8warehouse4", "boss")
    assert done["state"] == "issued"
