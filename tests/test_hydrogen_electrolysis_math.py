"""Exact-value and refusal tests for hydrogen electrolysis maths."""

from solarline.hydrogen_electrolysis_math import (
    avoided_co2_grams,
    compression_energy_wh,
    deionised_water_cost_cents,
    electrolyser_efficiency_bp,
    fuel_cell_output_wh,
    hydrogen_energy_wh,
    hydrogen_grams,
    hydrogen_kilograms,
    hydrogen_share_of_output_bp,
    round_trip_efficiency_bp,
    specific_energy_wh_per_kg,
    stack_power_w,
    storage_volume_litres,
    water_use_litres,
)
from tests.conftest import refuses


def test_hydrogen_grams_and_kilograms_from_electricity() -> None:
    assert hydrogen_grams(50_000, 7_000) == 1_050
    assert hydrogen_grams(33_330, 10_000) == 1_000
    assert hydrogen_kilograms(5_000_000, 7_000) == 105
    assert hydrogen_kilograms(33_330_000, 10_000) == 1_000


def test_electrolyser_efficiency_and_unknown() -> None:
    assert electrolyser_efficiency_bp(1_050, 50_000) == 6_999
    assert electrolyser_efficiency_bp(1_000, 33_330) == 10_000
    assert electrolyser_efficiency_bp(1_050, 0) is None


def test_water_use_includes_purification_loss() -> None:
    assert water_use_litres(1_050, 1_000) == 11
    assert water_use_litres(1_000, 0) == 9


def test_banked_energy_and_fuel_cell_return() -> None:
    assert hydrogen_energy_wh(1_050) == 34_996
    assert fuel_cell_output_wh(1_050, 5_000) == 17_498
    assert round_trip_efficiency_bp(7_000, 5_000) == 3_500


def test_storage_volume_shrinks_with_pressure() -> None:
    assert storage_volume_litres(1_050, 200) == 59
    assert storage_volume_litres(1_000, 1) == 11_123


def test_compression_energy_by_pressure_rise() -> None:
    assert compression_energy_wh(1_050, 30, 200) == 2_142
    assert compression_energy_wh(1_000, 200, 200) == 0


def test_specific_energy_and_unknown() -> None:
    assert specific_energy_wh_per_kg(50_000, 1_050) == 47_619
    assert specific_energy_wh_per_kg(50_000, 0) is None


def test_stack_power_from_cells_and_current() -> None:
    assert stack_power_w(100, 1_800, 500) == 9_000
    assert stack_power_w(77, 1_750, 333) == 4_487


def test_water_cost_co2_and_output_share() -> None:
    assert deionised_water_cost_cents(11, 2_000) == 22
    assert deionised_water_cost_cents(1_501, 2_000) == 3_002
    assert avoided_co2_grams(1_050, 10_000) == 9_450
    assert avoided_co2_grams(1_050, 8_000) == 7_560
    assert hydrogen_share_of_output_bp(35_000, 50_000) == 7_000
    assert hydrogen_share_of_output_bp(0, 0) is None


def test_impossible_efficiency_is_refused() -> None:
    refuses(lambda: electrolyser_efficiency_bp(2_000, 33_330))
    refuses(lambda: hydrogen_share_of_output_bp(50_001, 50_000))


def test_compression_downhill_and_pressure_bands_refused() -> None:
    refuses(lambda: compression_energy_wh(1_050, 200, 30))
    refuses(lambda: compression_energy_wh(1_050, 0, 200))
    refuses(lambda: storage_volume_litres(1_050, 0))
    refuses(lambda: storage_volume_litres(1_050, 1_001))


def test_negative_bp_and_stack_inputs_are_refused() -> None:
    refuses(lambda: hydrogen_grams(50_000, 10_001))
    refuses(lambda: hydrogen_kilograms(-1, 7_000))
    refuses(lambda: water_use_litres(1_050, -1))
    refuses(lambda: stack_power_w(0, 1_800, 500))
    refuses(lambda: avoided_co2_grams(1_050, 10_001))


def test_idle_electrolyser_edges_are_zero() -> None:
    assert hydrogen_grams(0, 7_000) == 0
    assert water_use_litres(0, 1_000) == 0
    assert round_trip_efficiency_bp(0, 5_000) == 0
    assert avoided_co2_grams(0, 10_000) == 0
    assert hydrogen_energy_wh(0) == 0
