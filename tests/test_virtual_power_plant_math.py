"""Exact-value and refusal tests for virtual power plant arithmetic."""

from solarline.virtual_power_plant_math import (
    aggregated_capacity_w,
    availability_payment_cents,
    baseline_adjustment_wh,
    capacity_shortfall_w,
    dispatchable_energy_wh,
    energy_payment_cents,
    event_delivery_bp,
    fleet_availability_bp,
    load_reduction_wh,
    minimum_bid_shortfall_w,
    net_settlement_cents,
    non_delivery_penalty_cents,
    ramp_capability_w_per_minute,
    rebound_wh,
    response_time_headroom_seconds,
    settlement_share_cents,
)
from tests.conftest import refuses


def test_aggregation_derates_by_availability() -> None:
    assert aggregated_capacity_w(100, 5_000, 9_000) == 450_000
    assert aggregated_capacity_w(3, 333, 3_333) == 332
    assert aggregated_capacity_w(0, 5_000, 9_000) == 0
    assert dispatchable_energy_wh(100_000, 120, 9_000) == 180_000
    assert dispatchable_energy_wh(1_000, 30, 5_000) == 250
    refuses(lambda: aggregated_capacity_w(-1, 5_000, 9_000))
    refuses(lambda: dispatchable_energy_wh(100_000, -1, 9_000))
    refuses(lambda: aggregated_capacity_w(100, 5_000, 10_001))


def test_capacity_shortfall_is_signed() -> None:
    assert capacity_shortfall_w(100_000, 80_000) == 20_000
    assert capacity_shortfall_w(80_000, 100_000) == -20_000
    assert capacity_shortfall_w(100_000, 100_000) == 0
    refuses(lambda: capacity_shortfall_w(-1, 0))
    refuses(lambda: capacity_shortfall_w(100_000, -1))


def test_event_delivery_and_fleet_availability() -> None:
    assert event_delivery_bp(9_000, 10_000) == 9_000
    assert event_delivery_bp(0, 0) is None
    refuses(lambda: event_delivery_bp(10_001, 10_000))
    assert fleet_availability_bp(90, 100) == 9_000
    assert fleet_availability_bp(0, 0) is None
    refuses(lambda: fleet_availability_bp(101, 100))


def test_settlement_components_and_net() -> None:
    assert availability_payment_cents(100_000, 500, 9_000) == 45_000
    assert energy_payment_cents(180_000, 25) == 4_500
    assert energy_payment_cents(999, 25) == 24
    assert non_delivery_penalty_cents(20_000, 50) == 1_000
    assert non_delivery_penalty_cents(999, 50) == 49
    assert net_settlement_cents(45_000, 4_500, 1_000) == 48_500
    assert net_settlement_cents(100, 100, 500) == -300
    refuses(lambda: availability_payment_cents(100_000, 500, 10_001))
    refuses(lambda: energy_payment_cents(-1, 25))
    refuses(lambda: net_settlement_cents(100, 100, -1))


def test_baseline_adjustment_and_load_reduction() -> None:
    assert baseline_adjustment_wh(10_000, 1_000) == 11_000
    assert baseline_adjustment_wh(10_000, -2_500) == 7_500
    assert baseline_adjustment_wh(999, 3_333) == 1_331
    assert baseline_adjustment_wh(10_000, -10_000) == 0
    refuses(lambda: baseline_adjustment_wh(10_000, 10_001))
    refuses(lambda: baseline_adjustment_wh(10_000, -10_001))
    assert load_reduction_wh(10_000, 7_000) == 3_000
    assert load_reduction_wh(7_000, 10_000) == -3_000
    refuses(lambda: load_reduction_wh(-1, 0))


def test_rebound_and_response_headroom() -> None:
    assert rebound_wh(3_000, 2_000) == 600
    assert rebound_wh(999, 3_333) == 332
    refuses(lambda: rebound_wh(3_000, 10_001))
    assert response_time_headroom_seconds(30, 12) == 18
    assert response_time_headroom_seconds(30, 45) == -15
    refuses(lambda: response_time_headroom_seconds(30, -1))


def test_ramp_capability_and_minimum_bid() -> None:
    assert ramp_capability_w_per_minute(100_000, 20) == 5_000
    assert ramp_capability_w_per_minute(1_000, 3) == 334
    assert ramp_capability_w_per_minute(0, 0) == 0
    assert ramp_capability_w_per_minute(1_000, 0) is None
    refuses(lambda: ramp_capability_w_per_minute(-1, 20))
    assert minimum_bid_shortfall_w(100_000, 80_000) == 20_000
    assert minimum_bid_shortfall_w(100_000, 120_000) == -20_000
    refuses(lambda: minimum_bid_shortfall_w(100_000, -1))


def test_settlement_share_truncates_toward_zero() -> None:
    assert settlement_share_cents(48_500, 2_000) == 9_700
    assert settlement_share_cents(-10_001, 5_000) == -5_000
    assert settlement_share_cents(999, 3_333) == 332
    assert settlement_share_cents(0, 5_000) == 0
    refuses(lambda: settlement_share_cents(1_000_000_000_001, 5_000))
    refuses(lambda: settlement_share_cents(48_500, 10_001))


def test_boundary_values_across_virtual_power_plant() -> None:
    assert aggregated_capacity_w(1, 1, 10_000) == 1
    assert dispatchable_energy_wh(60, 60, 10_000) == 60
    assert event_delivery_bp(1, 3) == 3_333
    assert net_settlement_cents(0, 0, 0) == 0
    assert rebound_wh(0, 5_000) == 0
    refuses(lambda: fleet_availability_bp(-1, 100))
    refuses(lambda: non_delivery_penalty_cents(100, -1))
