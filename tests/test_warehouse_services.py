"""Warehouse and stores workflow gates assert outcomes."""

from solarline import services_warehouse
from solarline.engine import Engine
from tests.conftest import (
    assert_gate,
    make_cycle_count,
    make_goods_issue,
    make_pallet_record,
    make_warehouse_location,
)


def test_mark_location_full_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_warehouse_location,
        services_warehouse.mark_location_full,
        "warehouse_location",
        "r8warehouse1bad",
        "r8warehouse1",
        "location_not_full",
        "full",
        path=(),
        bad={"used_pallets": "9"},
        good={"code": "A-01-01-2"},
    )


def test_reconcile_cycle_count_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_cycle_count,
        services_warehouse.reconcile_cycle_count,
        "cycle_count",
        "r8warehouse2bad",
        "r8warehouse2",
        "cycle_count_variance",
        "reconciled",
        path=("counted",),
        bad={"counted_units": "131"},
        good={"location_code": "A-01-01-2"},
    )


def test_pick_pallet_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_pallet_record,
        services_warehouse.pick_pallet,
        "pallet_record",
        "r8warehouse3bad",
        "r8warehouse3",
        "pallet_overweight",
        "picked",
        path=(),
        bad={"weight_kg": "1400"},
        good={"pallet_ref": "PAL-001-2"},
    )


def test_issue_goods_gate(seeded_engine: Engine) -> None:
    assert_gate(
        seeded_engine,
        make_goods_issue,
        services_warehouse.issue_goods,
        "goods_issue",
        "r8warehouse4bad",
        "r8warehouse4",
        "goods_over_stock",
        "issued",
        path=(),
        bad={"quantity": "90"},
        good={"part_ref": "MC4-SET-2"},
    )
