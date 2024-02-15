"""Exact-value and refusal tests for dispatch economics arithmetic."""

from solarline.dispatch_economics_math import (
    ancillary_service_stacking_cents,
    arbitrage_margin_cents,
    battery_wear_reserve_cents,
    capacity_accreditation_value_cents,
    degradation_cost_per_cycle_cents,
    demand_charge_saving_cents,
    dispatch_efficiency_net_bp,
    dispatch_forecast_error_cost_cents,
    opportunity_cost_of_reserve_cents,
    peak_shaving_value_cents,
    price_spread_capture_bp,
    reserve_market_revenue_cents,
)
from tests.conftest import refuses


def test_arbitrage_margin_signed_on_energy_moved() -> None:
    assert arbitrage_margin_cents(10_000, 9_000, 10, 30) == 170
    assert arbitrage_margin_cents(10_000, 9_000, 10, 5) == -55
    refuses(lambda: arbitrage_margin_cents(9_000, 10_000, 10, 30))
    refuses(lambda: arbitrage_margin_cents(10_000, 9_000, -1, 30))


def test_peak_shaving_value_per_billing_period() -> None:
    assert peak_shaving_value_cents(50_000, 1_200, 3) == 180_000
    assert peak_shaving_value_cents(0, 1_200, 3) == 0
    refuses(lambda: peak_shaving_value_cents(50_000, 1_200, 0))


def test_demand_charge_saving_negative_when_peak_rose() -> None:
    assert demand_charge_saving_cents(200_000, 150_000, 1_200) == 60_000
    assert demand_charge_saving_cents(200_000, 250_000, 1_200) == -60_000
    refuses(lambda: demand_charge_saving_cents(200_000, 150_000, 0))


def test_reserve_revenue_scaled_by_availability() -> None:
    assert reserve_market_revenue_cents(100_000, 50, 30, 9_000) == 135_000
    assert reserve_market_revenue_cents(100_000, 50, 30, 0) == 0
    refuses(lambda: reserve_market_revenue_cents(100_000, 50, 30, 10_001))
    refuses(lambda: reserve_market_revenue_cents(100_000, 50, 0, 9_000))


def test_degradation_cost_scales_with_cycle_depth() -> None:
    assert degradation_cost_per_cycle_cents(1_000_000, 5_000, 8_000) == 160
    assert degradation_cost_per_cycle_cents(1_000_000, 5_000, 0) == 0
    assert degradation_cost_per_cycle_cents(1, 3, 1) == 1
    refuses(lambda: degradation_cost_per_cycle_cents(1_000_000, 0, 8_000))


def test_net_efficiency_after_auxiliary_loads() -> None:
    assert dispatch_efficiency_net_bp(10_000, 9_000, 500) == 8_500
    assert dispatch_efficiency_net_bp(10_000, 9_000, 9_500) == -500
    assert dispatch_efficiency_net_bp(0, 0, 0) is None
    refuses(lambda: dispatch_efficiency_net_bp(9_000, 10_000, 0))
    refuses(lambda: dispatch_efficiency_net_bp(0, 0, 1))


def test_spread_capture_signed_and_bounded() -> None:
    assert price_spread_capture_bp(24, 30) == 8_000
    assert price_spread_capture_bp(-6, 30) == -2_000
    assert price_spread_capture_bp(0, 0) is None
    refuses(lambda: price_spread_capture_bp(31, 30))


def test_ancillary_stacking_nets_penalties() -> None:
    assert ancillary_service_stacking_cents(10_000, 5_000, 20_000, 8_000) == 27_000
    assert ancillary_service_stacking_cents(10_000, 5_000, 20_000, 40_000) == -5_000
    refuses(lambda: ancillary_service_stacking_cents(-1, 0, 0, 0))


def test_wear_reserve_provisions_reserved_share() -> None:
    assert battery_wear_reserve_cents(500_000, 20, 5_000) == 5_000
    assert battery_wear_reserve_cents(1, 1, 1) == 1
    refuses(lambda: battery_wear_reserve_cents(500_000, 20, 10_001))


def test_opportunity_cost_of_reserve_signed() -> None:
    assert opportunity_cost_of_reserve_cents(20_000, 30, 400) == 200
    assert opportunity_cost_of_reserve_cents(20_000, 30, 900) == -300
    assert opportunity_cost_of_reserve_cents(20_000, -10, 100) == -300
    refuses(lambda: opportunity_cost_of_reserve_cents(20_000, 100_001, 0))


def test_forecast_error_cost_on_absolute_gap() -> None:
    assert dispatch_forecast_error_cost_cents(10_000, 8_500, 40) == 60
    assert dispatch_forecast_error_cost_cents(10_000, 11_500, 40) == 60
    assert dispatch_forecast_error_cost_cents(10_000, 10_000, 40) == 0
    refuses(lambda: dispatch_forecast_error_cost_cents(-1, 0, 40))


def test_capacity_accreditation_pays_only_accredited_share() -> None:
    assert capacity_accreditation_value_cents(500_000, 8_000, 6_000, 2) == 4_800_000
    assert capacity_accreditation_value_cents(500_000, 0, 6_000, 2) == 0
    refuses(lambda: capacity_accreditation_value_cents(500_000, 8_000, 6_000, 0))


def test_zero_activity_earns_and_costs_nothing() -> None:
    assert arbitrage_margin_cents(0, 0, 10, 30) == 0
    assert ancillary_service_stacking_cents(0, 0, 0, 0) == 0
    assert battery_wear_reserve_cents(0, 20, 5_000) == 0
    assert opportunity_cost_of_reserve_cents(0, 30, 0) == 0


def test_full_capture_and_full_availability() -> None:
    assert price_spread_capture_bp(30, 30) == 10_000
    assert reserve_market_revenue_cents(100_000, 50, 30, 10_000) == 150_000
    assert dispatch_efficiency_net_bp(10_000, 10_000, 0) == 10_000


def test_part_units_floor_except_provisions() -> None:
    assert peak_shaving_value_cents(1_500, 1_200, 1) == 1_800
    assert demand_charge_saving_cents(1_500, 0, 1_200) == 1_800
    assert degradation_cost_per_cycle_cents(999, 1_000, 10_000) == 1
    assert dispatch_forecast_error_cost_cents(1, 0, 40) == 0


def test_accreditation_scales_with_term() -> None:
    assert capacity_accreditation_value_cents(500_000, 8_000, 6_000, 1) == 2_400_000
    refuses(lambda: capacity_accreditation_value_cents(500_000, 10_001, 6_000, 1))
