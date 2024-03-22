"""Exact-value and refusal tests for net-zero balance arithmetic."""

from __future__ import annotations

from solarline.net_zero_math import (
    annual_consumption_wh,
    battery_capacity_for_surplus_wh,
    deficit_wh,
    energy_use_intensity_wh_per_m2,
    export_share_of_generation_bp,
    grid_import_share_bp,
    net_energy_balance_wh,
    net_zero_gap_bp,
    offset_fraction_bp,
    peak_net_demand_w,
    renewable_fraction_bp,
    required_additional_generation_wh,
    required_capacity_w,
    seasonal_balance_wh,
    self_sufficiency_bp,
    surplus_wh,
)
from tests.conftest import refuses


def test_balance_surplus_and_deficit_are_signed() -> None:
    assert net_energy_balance_wh(5_000, 3_000) == 2_000
    assert net_energy_balance_wh(3_000, 5_000) == -2_000
    assert surplus_wh(6_000, 5_000) == 1_000
    assert surplus_wh(4_000, 5_000) == 0
    assert deficit_wh(5_000, 4_000) == 1_000
    assert deficit_wh(5_000, 6_000) == 0
    refuses(lambda: net_energy_balance_wh(-1, 3_000))
    refuses(lambda: surplus_wh(6_000, -1))
    refuses(lambda: deficit_wh(-1, 4_000))


def test_offset_fraction_and_gap() -> None:
    assert offset_fraction_bp(6_000, 5_000) == 12_000
    assert offset_fraction_bp(4_000, 5_000) == 8_000
    assert offset_fraction_bp(1, 3) == 3_333
    assert offset_fraction_bp(6_000, 0) is None
    assert net_zero_gap_bp(4_000, 5_000) == 2_000
    assert net_zero_gap_bp(6_000, 5_000) == -2_000
    assert net_zero_gap_bp(2, 3) == 3_333
    assert net_zero_gap_bp(4, 3) == -3_333
    assert net_zero_gap_bp(6_000, 0) is None
    refuses(lambda: offset_fraction_bp(-1, 5_000))
    refuses(lambda: net_zero_gap_bp(4_000, -1))


def test_required_generation_and_capacity_round_up() -> None:
    assert required_additional_generation_wh(10_000, 6_000, 10_000) == 4_000
    assert required_additional_generation_wh(10_000, 6_000, 8_000) == 2_000
    assert required_additional_generation_wh(10_000, 9_000, 8_000) == 0
    assert required_additional_generation_wh(3, 0, 3_333) == 1
    assert required_capacity_w(4_000_000, 1_600) == 2_500
    assert required_capacity_w(4_000_001, 1_600) == 2_501
    assert required_capacity_w(0, 1_600) == 0
    refuses(lambda: required_additional_generation_wh(10_000, 6_000, 10_001))
    refuses(lambda: required_capacity_w(4_000_000, 0))
    refuses(lambda: required_capacity_w(-1, 1_600))


def test_annual_consumption_and_intensity() -> None:
    assert annual_consumption_wh(20_000, 365) == 7_300_000
    assert annual_consumption_wh(20_000, 366) == 7_320_000
    assert energy_use_intensity_wh_per_m2(7_300_000, 100) == 73_000
    assert energy_use_intensity_wh_per_m2(100, 3) == 33
    assert energy_use_intensity_wh_per_m2(7_300_000, 0) is None
    refuses(lambda: annual_consumption_wh(20_000, 0))
    refuses(lambda: annual_consumption_wh(20_000, 367))
    refuses(lambda: energy_use_intensity_wh_per_m2(-1, 100))


def test_consumption_and_generation_shares() -> None:
    assert self_sufficiency_bp(4_000, 5_000) == 8_000
    assert self_sufficiency_bp(0, 0) is None
    assert grid_import_share_bp(1_000, 5_000) == 2_000
    assert export_share_of_generation_bp(2_000, 6_000) == 3_333
    assert renewable_fraction_bp(4_500, 5_000) == 9_000
    assert renewable_fraction_bp(0, 0) is None
    refuses(lambda: self_sufficiency_bp(6_000, 5_000))
    refuses(lambda: grid_import_share_bp(6_000, 5_000))
    refuses(lambda: export_share_of_generation_bp(7_000, 6_000))
    refuses(lambda: renewable_fraction_bp(6_000, 5_000))


def test_peak_seasonal_and_storage() -> None:
    assert peak_net_demand_w(8_000, 3_000) == 5_000
    assert peak_net_demand_w(3_000, 8_000) == -5_000
    assert seasonal_balance_wh(5_000, 3_000) == 2_000
    assert seasonal_balance_wh(3_000, 5_000) == -2_000
    assert battery_capacity_for_surplus_wh(10_000, 8_000) == 8_000
    assert battery_capacity_for_surplus_wh(3, 3_333) == 1
    assert battery_capacity_for_surplus_wh(10_000, 0) == 0
    refuses(lambda: peak_net_demand_w(-1, 3_000))
    refuses(lambda: seasonal_balance_wh(5_000, -1))
    refuses(lambda: battery_capacity_for_surplus_wh(10_000, 10_001))


def test_zero_inputs_are_exact_not_refused() -> None:
    assert net_energy_balance_wh(0, 0) == 0
    assert offset_fraction_bp(0, 5_000) == 0
    assert required_additional_generation_wh(0, 0, 10_000) == 0
    assert annual_consumption_wh(0, 365) == 0
    assert energy_use_intensity_wh_per_m2(0, 100) == 0
    assert self_sufficiency_bp(0, 5_000) == 0
    assert net_zero_gap_bp(5_000, 5_000) == 0
    assert peak_net_demand_w(0, 0) == 0
    assert seasonal_balance_wh(0, 0) == 0
