"""Exact-value and refusal tests for solar carport arithmetic."""

from solarline.solar_carport_math import (
    annual_generation_wh,
    canopy_area_dm2,
    canopy_capacity_w,
    charging_revenue_cents,
    ev_charging_energy_wh,
    ev_sessions_supported,
    export_energy_wh,
    foundation_concrete_litres,
    parking_coverage_bp,
    revenue_per_bay_cents,
    simple_return_bp,
    steel_per_bay_kg,
    total_steel_kg,
)
from tests.conftest import refuses


def test_canopy_capacity_and_coverage() -> None:
    assert canopy_capacity_w(40, 3_200) == 128_000
    assert parking_coverage_bp(40, 100) == 4_000
    assert parking_coverage_bp(0, 0) is None


def test_canopy_area_from_bay_dimensions() -> None:
    assert canopy_area_dm2(40, 2_500, 5_000) == 50_000
    assert canopy_area_dm2(7, 2_400, 4_800) == 8_064


def test_steel_intensity_and_order_with_contingency() -> None:
    assert steel_per_bay_kg(20_001, 40) == 500
    assert steel_per_bay_kg(20_000, 0) is None
    assert total_steel_kg(40, 500, 500) == 21_000
    assert total_steel_kg(7, 333, 777) == 2_513


def test_ev_demand_and_whole_sessions() -> None:
    assert ev_charging_energy_wh(30, 30_000, 8_000) == 720_000
    assert ev_sessions_supported(720_000, 30_000) == 24
    assert ev_sessions_supported(719_999, 30_000) == 23


def test_charging_revenue_truncates() -> None:
    assert charging_revenue_cents(720_000, 45) == 32_400
    assert charging_revenue_cents(1_501, 45) == 67


def test_annual_generation_after_derating() -> None:
    assert annual_generation_wh(128_000, 1_600, 8_500) == 174_080_000
    assert annual_generation_wh(128_000, 0, 8_500) == 0


def test_export_is_generation_less_self_use() -> None:
    assert export_energy_wh(174_080_000, 100_000_000) == 74_080_000
    assert export_energy_wh(100_000, 100_000) == 0


def test_revenue_per_bay_and_unknown() -> None:
    assert revenue_per_bay_cents(400_001, 40) == 10_000
    assert revenue_per_bay_cents(400_000, 0) is None


def test_foundation_concrete_with_waste_per_post() -> None:
    assert foundation_concrete_litres(20, 800, 1_000) == 17_600
    assert foundation_concrete_litres(7, 333, 777) == 2_513


def test_simple_return_and_unknown_without_capital() -> None:
    assert simple_return_bp(400_000, 5_000_000) == 800
    assert simple_return_bp(333_333, 777_777) == 4_285
    assert simple_return_bp(400_000, 0) is None


def test_self_use_beyond_generation_is_refused() -> None:
    refuses(lambda: export_energy_wh(100_000, 100_001))
    refuses(lambda: parking_coverage_bp(101, 100))


def test_dimensions_and_sessions_are_refused_when_invalid() -> None:
    refuses(lambda: canopy_area_dm2(40, 0, 5_000))
    refuses(lambda: canopy_area_dm2(40, 2_500, 0))
    refuses(lambda: ev_sessions_supported(720_000, 0))
    refuses(lambda: annual_generation_wh(128_000, 8_761, 8_500))


def test_negative_and_bp_inputs_are_refused() -> None:
    refuses(lambda: canopy_capacity_w(-1, 3_200))
    refuses(lambda: total_steel_kg(40, 500, 10_001))
    refuses(lambda: ev_charging_energy_wh(30, 30_000, -1))
    refuses(lambda: foundation_concrete_litres(20, 800, 10_001))
    refuses(lambda: simple_return_bp(-1, 5_000_000))


def test_empty_site_and_full_coverage_edges() -> None:
    assert canopy_capacity_w(0, 3_200) == 0
    assert parking_coverage_bp(100, 100) == 10_000
    assert ev_charging_energy_wh(0, 30_000, 8_000) == 0
    assert simple_return_bp(0, 5_000_000) == 0
