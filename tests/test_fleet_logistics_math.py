"""Exact-value and refusal tests for fleet and delivery arithmetic."""

from solarline.fleet_logistics_math import (
    average_drop_weight_kg,
    cost_per_delivery_cents,
    deliveries_per_hour_milli,
    distance_per_delivery_m,
    emissions_grams,
    emissions_per_drop_grams,
    empty_running_share_bp,
    fleet_availability_bp,
    fuel_cost_cents,
    fuel_used_ml,
    load_factor_bp,
    route_distance_m,
    route_margin_bp,
    vehicle_days_needed,
)
from tests.conftest import refuses


def test_route_distance_adds_out_back_and_detour() -> None:
    assert route_distance_m(12_000, 11_500, 500) == 24_000
    assert route_distance_m(0, 0, 0) == 0


def test_fuel_used_and_its_cost() -> None:
    assert fuel_used_ml(24_000, 120) == 2_880
    assert fuel_used_ml(999, 100) == 99
    assert fuel_cost_cents(2_880, 180) == 518
    assert fuel_cost_cents(0, 180) == 0


def test_cost_per_delivery_truncates_and_unknown() -> None:
    assert cost_per_delivery_cents(10_000, 8) == 1_250
    assert cost_per_delivery_cents(999, 10) == 99
    assert cost_per_delivery_cents(10_000, 0) is None


def test_load_factor_and_empty_running() -> None:
    assert load_factor_bp(750, 1_000) == 7_500
    assert empty_running_share_bp(3_000, 24_000) == 1_250
    assert load_factor_bp(0, 0) is None
    assert empty_running_share_bp(0, 0) is None


def test_emissions_total_and_per_drop() -> None:
    assert emissions_grams(24_000, 250) == 6_000
    assert emissions_per_drop_grams(6_000, 8) == 750
    assert emissions_per_drop_grams(6_000, 0) is None


def test_deliveries_per_hour_in_thousandths() -> None:
    assert deliveries_per_hour_milli(8, 240) == 2_000
    assert deliveries_per_hour_milli(1, 90) == 666
    assert deliveries_per_hour_milli(8, 0) is None


def test_average_drop_and_distance_per_delivery() -> None:
    assert average_drop_weight_kg(750, 8) == 93
    assert average_drop_weight_kg(750, 0) is None
    assert distance_per_delivery_m(24_000, 8) == 3_000
    assert distance_per_delivery_m(24_000, 0) is None


def test_vehicle_days_needed_rounds_up() -> None:
    assert vehicle_days_needed(23, 10) == 3
    assert vehicle_days_needed(20, 10) == 2
    assert vehicle_days_needed(0, 10) == 0


def test_fleet_availability_share() -> None:
    assert fleet_availability_bp(9, 12) == 7_500
    assert fleet_availability_bp(12, 12) == 10_000
    assert fleet_availability_bp(0, 0) is None


def test_route_margin_stays_signed() -> None:
    assert route_margin_bp(12_500, 10_000) == 2_500
    assert route_margin_bp(8_000, 10_000) == -2_000
    assert route_margin_bp(99_999, 100_000) == 0
    assert route_margin_bp(12_500, 0) is None


def test_overload_and_contradictory_shares_are_refused() -> None:
    refuses(lambda: load_factor_bp(1_001, 1_000))
    refuses(lambda: empty_running_share_bp(24_001, 24_000))
    refuses(lambda: fleet_availability_bp(13, 12))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: route_distance_m(-1, 0, 0))
    refuses(lambda: fuel_used_ml(1_000, 0))
    refuses(lambda: fuel_used_ml(1_000, 2_001))
    refuses(lambda: fuel_cost_cents(-1, 180))
    refuses(lambda: cost_per_delivery_cents(1_000, -1))
    refuses(lambda: emissions_grams(1_000, 0))
    refuses(lambda: emissions_per_drop_grams(-1, 8))
    refuses(lambda: deliveries_per_hour_milli(-1, 60))
    refuses(lambda: average_drop_weight_kg(-1, 8))
    refuses(lambda: vehicle_days_needed(10, 0))
    refuses(lambda: distance_per_delivery_m(-1, 8))
    refuses(lambda: route_margin_bp(-1, 10_000))
