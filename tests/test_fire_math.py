"""Exact-value and refusal tests for fire risk and suppression arithmetic."""

from solarline.fire_math import (
    arc_fault_energy_wh,
    battery_enclosure_vent_area_cm2,
    cable_fire_rating_margin_minutes,
    defensible_space_width_mm,
    emergency_access_width_margin_mm,
    fire_break_effectiveness_bp,
    fire_insurance_loading_bp,
    fire_watch_interval_minutes,
    inverter_thermal_runaway_margin_celsius,
    smoke_detection_coverage_bp,
    suppression_water_volume_litres,
    vegetation_fuel_load_kg_per_ha,
)
from tests.conftest import refuses


def test_fuel_load_follows_height_and_ground_cover() -> None:
    assert vegetation_fuel_load_kg_per_ha(500, 8_000) == 4_000
    assert vegetation_fuel_load_kg_per_ha(250, 4_000) == 1_000
    assert vegetation_fuel_load_kg_per_ha(0, 8_000) == 0


def test_break_effectiveness_saturates_with_width() -> None:
    assert fire_break_effectiveness_bp(3_000, 3_000) == 5_000
    assert fire_break_effectiveness_bp(9_000, 1_000) == 9_000
    assert fire_break_effectiveness_bp(0, 2_000) == 0


def test_no_break_and_no_flame_is_unknown_not_zero() -> None:
    assert fire_break_effectiveness_bp(0, 0) is None


def test_thermal_margin_signs_past_the_runaway_threshold() -> None:
    assert inverter_thermal_runaway_margin_celsius(150, 90) == 60
    assert inverter_thermal_runaway_margin_celsius(120, 120) == 0
    assert inverter_thermal_runaway_margin_celsius(120, 135) == -15


def test_arc_energy_is_power_times_burn_duration() -> None:
    assert arc_fault_energy_wh(1_000, 10, 360) == 1_000
    assert arc_fault_energy_wh(1_500, 20, 60) == 500
    assert arc_fault_energy_wh(1_500, 20, 0) == 0


def test_suppression_volume_sizes_the_water_supply() -> None:
    assert suppression_water_volume_litres(100, 2, 30) == 6_000
    assert suppression_water_volume_litres(50, 3, 10) == 1_500


def test_watch_interval_halves_when_watchers_double() -> None:
    assert fire_watch_interval_minutes(2_000, 50, 1) == 40
    assert fire_watch_interval_minutes(2_000, 50, 2) == 20
    assert fire_watch_interval_minutes(1_000, 60, 1) == 17


def test_cable_rating_margin_against_the_evacuation_window() -> None:
    cases = [(90, 60, 30), (60, 60, 0), (30, 60, -30)]
    for rated, required, expected in cases:
        assert cable_fire_rating_margin_minutes(rated, required) == expected


def test_vent_area_scales_with_cells_and_safety_margin() -> None:
    assert battery_enclosure_vent_area_cm2(100, 50, 2_000) == 6_000
    assert battery_enclosure_vent_area_cm2(100, 50, 0) == 5_000
    assert battery_enclosure_vent_area_cm2(0, 50, 2_000) == 0


def test_detection_coverage_and_the_unstated_area() -> None:
    assert smoke_detection_coverage_bp(80, 100) == 8_000
    assert smoke_detection_coverage_bp(100, 100) == 10_000
    assert smoke_detection_coverage_bp(0, 0) is None


def test_insurance_loading_grows_with_standing_fuel() -> None:
    assert fire_insurance_loading_bp(500, 4_000) == 900
    assert fire_insurance_loading_bp(500, 0) == 500
    assert fire_insurance_loading_bp(0, 10_000) == 1_000


def test_defensible_space_is_three_heights_plus_slope() -> None:
    assert defensible_space_width_mm(1_000, 2_000) == 3_200
    assert defensible_space_width_mm(500, 0) == 1_500
    assert defensible_space_width_mm(0, 5_000) == 0


def test_access_margin_counts_clearance_on_both_sides() -> None:
    assert emergency_access_width_margin_mm(6_000, 2_500, 500) == 2_500
    assert emergency_access_width_margin_mm(3_500, 2_500, 500) == 0
    assert emergency_access_width_margin_mm(3_000, 2_500, 500) == -500


def test_out_of_band_temperatures_and_heights_refuse() -> None:
    refuses(lambda: inverter_thermal_runaway_margin_celsius(301, 90))
    refuses(lambda: inverter_thermal_runaway_margin_celsius(150, -41))
    refuses(lambda: vegetation_fuel_load_kg_per_ha(5_001, 8_000))
    refuses(lambda: defensible_space_width_mm(-100, 0))


def test_impossible_shares_and_coverage_refuse() -> None:
    refuses(lambda: vegetation_fuel_load_kg_per_ha(500, 10_001))
    refuses(lambda: smoke_detection_coverage_bp(101, 100))
    refuses(lambda: fire_insurance_loading_bp(9_900, 4_000))
    refuses(lambda: battery_enclosure_vent_area_cm2(10, 50, -1))


def test_missing_watchers_or_speed_refuse() -> None:
    refuses(lambda: fire_watch_interval_minutes(2_000, 50, 0))
    refuses(lambda: fire_watch_interval_minutes(2_000, 0, 2))
    refuses(lambda: emergency_access_width_margin_mm(6_000, 0, 500))
