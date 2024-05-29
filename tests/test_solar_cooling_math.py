"""Exact-value and refusal tests for solar cooling arithmetic."""

from solarline.solar_cooling_math import (
    absorption_heat_input_wh,
    annual_cooling_savings_cents,
    avoided_peak_demand_w,
    backup_heat_wh,
    chilled_water_storage_litres,
    chiller_capacity_tons_x100,
    cooling_load_wh,
    cop_bp_from_energies,
    demand_charge_saving_cents,
    energy_savings_cents,
    solar_cooling_fraction_bp,
    solar_heat_available_wh,
    storage_discharge_hours,
)
from tests.conftest import refuses


def test_cooling_load_over_occupied_hours() -> None:
    assert cooling_load_wh(10_000, 80, 10) == 80_000
    assert cooling_load_wh(3_333, 77, 9) == 23_097
    assert cooling_load_wh(10_000, 80, 0) == 0


def test_absorption_heat_input_rounds_up() -> None:
    assert absorption_heat_input_wh(80_000, 7_000) == 114_286
    assert absorption_heat_input_wh(80_001, 7_000) == 114_288


def test_cop_from_energies_and_unknown() -> None:
    assert cop_bp_from_energies(80_000, 114_286) == 6_999
    assert cop_bp_from_energies(350_000, 100_000) == 35_000
    assert cop_bp_from_energies(80_000, 0) is None


def test_chilled_water_storage_volume() -> None:
    assert chilled_water_storage_litres(80_000, 60) == 11_465
    assert chilled_water_storage_litres(10_000, 55) == 1_564


def test_solar_heat_fraction_and_backup() -> None:
    assert solar_heat_available_wh(2_000, 6_000, 5_000) == 60_000
    assert solar_cooling_fraction_bp(60_000, 114_286) == 5_249
    assert solar_cooling_fraction_bp(0, 0) is None
    assert backup_heat_wh(114_286, 60_000) == 54_286


def test_energy_savings_signed_and_truncating() -> None:
    assert energy_savings_cents(50_000, 20_000, 30) == 900
    assert energy_savings_cents(20_000, 50_001, 30) == -900
    assert energy_savings_cents(20_000, 20_001, 30) == 0


def test_avoided_peak_demand_stays_signed() -> None:
    assert avoided_peak_demand_w(12_000, 4_000) == 8_000
    assert avoided_peak_demand_w(4_000, 12_000) == -8_000


def test_demand_charge_and_annual_savings() -> None:
    assert demand_charge_saving_cents(8_000, 1_500, 6) == 72_000
    assert demand_charge_saving_cents(8_333, 1_500, 6) == 74_997
    assert annual_cooling_savings_cents(900, 180, 9_000) == 145_800


def test_capacity_tons_and_storage_hours() -> None:
    assert chiller_capacity_tons_x100(35_170) == 1_000
    assert chiller_capacity_tons_x100(10_000) == 284
    assert storage_discharge_hours(80_000, 10_000) == 8
    assert storage_discharge_hours(89_999, 10_000) == 8


def test_solar_heat_beyond_demand_is_refused() -> None:
    refuses(lambda: backup_heat_wh(60_000, 60_001))
    refuses(lambda: solar_cooling_fraction_bp(60_001, 60_000))


def test_cop_band_and_hours_are_refused_outside_model() -> None:
    refuses(lambda: absorption_heat_input_wh(80_000, 0))
    refuses(lambda: absorption_heat_input_wh(80_000, 20_001))
    refuses(lambda: cooling_load_wh(10_000, 80, 25))
    refuses(lambda: demand_charge_saving_cents(8_000, 1_500, 13))


def test_negative_and_bp_inputs_are_refused() -> None:
    refuses(lambda: chilled_water_storage_litres(80_000, 0))
    refuses(lambda: solar_heat_available_wh(2_000, 6_000, 10_001))
    refuses(lambda: energy_savings_cents(-1, 20_000, 30))
    refuses(lambda: annual_cooling_savings_cents(900, 367, 9_000))
    refuses(lambda: storage_discharge_hours(80_000, 0))


def test_idle_plant_edges_are_zero_not_unknown() -> None:
    assert cooling_load_wh(0, 80, 10) == 0
    assert cop_bp_from_energies(0, 100_000) == 0
    assert chiller_capacity_tons_x100(0) == 0
    assert avoided_peak_demand_w(5_000, 5_000) == 0
    assert annual_cooling_savings_cents(900, 0, 9_000) == 0
    assert storage_discharge_hours(0, 10_000) == 0
