"""Exact-value and refusal tests for geothermal exchange arithmetic."""

from solarline.geothermal_exchange_math import (
    annual_heating_savings_cents,
    borehole_count,
    borehole_length_metres,
    electricity_input_wh,
    geothermal_payback_years_x10,
    glycol_volume_litres,
    ground_heat_wh,
    ground_share_bp,
    heat_extraction_w,
    heat_pump_cop_bp,
    heating_capacity_margin_bp,
    loop_flow_litres_per_minute,
    specific_drilling_cost_cents_per_metre,
)
from tests.conftest import refuses


def test_borehole_length_and_count_round_up() -> None:
    assert borehole_length_metres(10_000, 50) == 200
    assert borehole_length_metres(10_001, 50) == 201
    assert borehole_count(200, 120) == 2
    assert borehole_count(240, 120) == 2


def test_heat_extraction_at_utilisation() -> None:
    assert heat_extraction_w(200, 50, 8_000) == 8_000
    assert heat_extraction_w(200, 50, 0) == 0


def test_ground_heat_is_delivered_less_electricity() -> None:
    assert ground_heat_wh(40_000, 40_000) == 30_000
    assert ground_heat_wh(33_333, 35_000) == 23_809
    assert ground_heat_wh(40_000, 10_000) == 0


def test_electricity_input_rounds_up() -> None:
    assert electricity_input_wh(40_000, 40_000) == 10_000
    assert electricity_input_wh(40_001, 40_000) == 10_001


def test_heat_pump_cop_and_unknown() -> None:
    assert heat_pump_cop_bp(40_000, 10_000) == 40_000
    assert heat_pump_cop_bp(10_000, 10_000) == 10_000
    assert heat_pump_cop_bp(40_000, 0) is None


def test_ground_share_of_delivered_heat() -> None:
    assert ground_share_bp(30_000, 40_000) == 7_500
    assert ground_share_bp(0, 0) is None


def test_loop_flow_and_glycol_fill() -> None:
    assert loop_flow_litres_per_minute(10_000, 50) == 29
    assert loop_flow_litres_per_minute(6_977, 10) == 100
    assert glycol_volume_litres(600, 3_000) == 180
    assert glycol_volume_litres(601, 3_333) == 200


def test_annual_savings_stay_signed() -> None:
    assert annual_heating_savings_cents(120_000, 40_000) == 80_000
    assert annual_heating_savings_cents(40_000, 120_000) == -80_000


def test_payback_in_tenths_of_a_year() -> None:
    assert geothermal_payback_years_x10(800_000, 80_000) == 100
    assert geothermal_payback_years_x10(800_001, 80_000) == 101
    assert geothermal_payback_years_x10(800_000, 0) is None


def test_drilling_cost_intensity_and_unknown() -> None:
    assert specific_drilling_cost_cents_per_metre(1_000_001, 200) == 5_000
    assert specific_drilling_cost_cents_per_metre(1_000_000, 0) is None


def test_capacity_margin_signed_and_truncating() -> None:
    assert heating_capacity_margin_bp(12_000, 10_000) == 2_000
    assert heating_capacity_margin_bp(8_001, 10_000) == -1_999
    assert heating_capacity_margin_bp(9_999, 10_000) == -1
    assert heating_capacity_margin_bp(12_000, 0) is None


def test_cop_below_unity_is_refused() -> None:
    refuses(lambda: heat_pump_cop_bp(9_999, 10_000))
    refuses(lambda: ground_share_bp(40_001, 40_000))


def test_cop_band_and_zero_rates_are_refused() -> None:
    refuses(lambda: ground_heat_wh(40_000, 9_999))
    refuses(lambda: ground_heat_wh(40_000, 60_001))
    refuses(lambda: electricity_input_wh(40_000, 0))
    refuses(lambda: borehole_length_metres(10_000, 0))
    refuses(lambda: borehole_count(200, 0))
    refuses(lambda: loop_flow_litres_per_minute(10_000, 0))


def test_negative_and_bp_inputs_are_refused() -> None:
    refuses(lambda: heat_extraction_w(200, 50, 10_001))
    refuses(lambda: glycol_volume_litres(600, -1))
    refuses(lambda: annual_heating_savings_cents(-1, 40_000))
    refuses(lambda: geothermal_payback_years_x10(800_000, -1))
