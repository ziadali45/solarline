"""Exact-value and refusal tests for warehouse throughput arithmetic."""

from solarline.warehouse_throughput_math import (
    cost_per_order_cents,
    cost_variance_bp,
    dock_utilisation_bp,
    inventory_turns_milli,
    labour_minutes_per_order,
    order_cycle_minutes,
    orders_per_labour_hour_milli,
    pick_accuracy_bp,
    picks_per_hour_milli,
    putaway_backlog_days,
    receiving_discrepancy_bp,
    shrinkage_bp,
    space_per_pallet_cm2,
    storage_density_bp,
    throughput_gap_orders,
)
from tests.conftest import refuses


def test_picks_per_hour_in_thousandths() -> None:
    assert picks_per_hour_milli(300, 120) == 150_000
    assert picks_per_hour_milli(1, 7) == 8_571
    assert picks_per_hour_milli(300, 0) is None


def test_dock_and_storage_occupancy() -> None:
    assert dock_utilisation_bp(360, 480) == 7_500
    assert storage_density_bp(850, 1_000) == 8_500
    assert dock_utilisation_bp(0, 0) is None
    assert storage_density_bp(0, 0) is None


def test_order_cycle_adds_queue_pick_and_pack() -> None:
    assert order_cycle_minutes(30, 45, 15) == 90
    assert order_cycle_minutes(0, 0, 0) == 0


def test_shrinkage_accuracy_and_receiving_shares() -> None:
    assert shrinkage_bp(15, 1_000) == 150
    assert pick_accuracy_bp(990, 1_000) == 9_900
    assert receiving_discrepancy_bp(5, 200) == 250
    assert shrinkage_bp(0, 0) is None
    assert pick_accuracy_bp(0, 0) is None
    assert receiving_discrepancy_bp(0, 0) is None


def test_orders_per_labour_hour_and_cost_per_order() -> None:
    assert orders_per_labour_hour_milli(40, 120) == 20_000
    assert orders_per_labour_hour_milli(40, 0) is None
    assert cost_per_order_cents(50_000, 40) == 1_250
    assert cost_per_order_cents(50_000, 0) is None


def test_putaway_backlog_days_rounds_up() -> None:
    assert putaway_backlog_days(23, 10) == 3
    assert putaway_backlog_days(20, 10) == 2
    assert putaway_backlog_days(0, 10) == 0


def test_inventory_turns_and_space_per_pallet() -> None:
    assert inventory_turns_milli(5_000, 2_000) == 2_500
    assert inventory_turns_milli(5_000, 0) is None
    assert space_per_pallet_cm2(2_000_000, 100) == 20_000
    assert space_per_pallet_cm2(2_000_000, 0) is None


def test_throughput_gap_and_labour_minutes_per_order() -> None:
    assert throughput_gap_orders(100, 85) == 15
    assert throughput_gap_orders(80, 95) == -15
    assert labour_minutes_per_order(480, 40) == 12
    assert labour_minutes_per_order(480, 0) is None


def test_cost_variance_is_signed_against_budget() -> None:
    assert cost_variance_bp(11_000, 10_000) == 1_000
    assert cost_variance_bp(9_000, 10_000) == -1_000
    assert cost_variance_bp(99_999, 100_000) == 0
    assert cost_variance_bp(11_000, 0) is None


def test_occupancy_above_the_building_is_refused() -> None:
    refuses(lambda: dock_utilisation_bp(481, 480))
    refuses(lambda: storage_density_bp(1_001, 1_000))
    refuses(lambda: shrinkage_bp(1_001, 1_000))
    refuses(lambda: pick_accuracy_bp(1_001, 1_000))
    refuses(lambda: receiving_discrepancy_bp(201, 200))


def test_negative_inputs_and_zero_rates_are_refused() -> None:
    refuses(lambda: picks_per_hour_milli(-1, 60))
    refuses(lambda: order_cycle_minutes(-1, 0, 0))
    refuses(lambda: orders_per_labour_hour_milli(-1, 60))
    refuses(lambda: cost_per_order_cents(-1, 40))
    refuses(lambda: putaway_backlog_days(10, 0))
    refuses(lambda: inventory_turns_milli(-1, 2_000))
    refuses(lambda: space_per_pallet_cm2(-1, 100))
    refuses(lambda: throughput_gap_orders(-1, 85))
    refuses(lambda: labour_minutes_per_order(-1, 40))
    refuses(lambda: cost_variance_bp(-1, 10_000))
