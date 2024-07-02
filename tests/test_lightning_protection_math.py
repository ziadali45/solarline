"""Exact-value and refusal tests for lightning protection sizing."""

from solarline.lightning_protection_math import (
    air_terminal_height_margin_mm,
    conductor_cross_section_mm2,
    conductor_mass_grams,
    down_conductor_count,
    down_conductor_current_amps,
    down_conductor_spacing_mm,
    earth_electrode_count_required,
    earth_resistance_milliohms,
    interception_efficiency_bp,
    mesh_width_mm,
    parallel_earth_resistance_milliohms,
    protected_radius_mm,
    resistance_margin_bp,
    rolling_sphere_radius_mm,
    separation_distance_mm,
)
from tests.conftest import refuses


def test_sphere_radius_tightens_with_protection_level() -> None:
    assert rolling_sphere_radius_mm(1) == 20_000
    assert rolling_sphere_radius_mm(2) == 30_000
    assert rolling_sphere_radius_mm(3) == 45_000
    assert rolling_sphere_radius_mm(4) == 60_000


def test_protected_radius_under_the_sphere() -> None:
    assert protected_radius_mm(30_000, 10_000) == 22_360
    assert protected_radius_mm(20_000, 20_000) == 20_000
    assert protected_radius_mm(45_000, 5_000) == 20_615
    assert protected_radius_mm(30_000, 0) == 0


def test_down_conductor_count_and_spacing() -> None:
    assert down_conductor_count(120, 20) == 6
    assert down_conductor_count(121, 20) == 7
    assert down_conductor_count(0, 20) == 0
    assert down_conductor_spacing_mm(120_000, 6) == 20_000
    assert down_conductor_spacing_mm(100_000, 3) == 33_333
    assert down_conductor_spacing_mm(120_000, 0) is None


def test_earth_resistance_single_and_parallel() -> None:
    assert earth_resistance_milliohms(100, 3_000) == 33_333
    assert earth_resistance_milliohms(333, 7_000) == 47_571
    assert parallel_earth_resistance_milliohms(33_333, 4) == 8_333
    assert parallel_earth_resistance_milliohms(33_333, 0) is None


def test_electrodes_required_for_a_target() -> None:
    assert earth_electrode_count_required(33_333, 10_000) == 4
    assert earth_electrode_count_required(30_000, 10_000) == 3
    assert earth_electrode_count_required(0, 10_000) == 0


def test_separation_distance_coefficients() -> None:
    assert separation_distance_mm(10_000, 800, 5_000, 10_000) == 400
    assert separation_distance_mm(9_999, 333, 3_333, 5_000) == 221
    assert separation_distance_mm(10_000, 0, 5_000, 10_000) == 0


def test_terminal_clearance_and_current_sharing() -> None:
    assert air_terminal_height_margin_mm(12_000, 10_000) == 2_000
    assert air_terminal_height_margin_mm(9_000, 10_000) == -1_000
    assert down_conductor_current_amps(100_000, 6) == 16_666
    assert down_conductor_current_amps(100_000, 0) is None


def test_conductor_section_and_mass() -> None:
    assert conductor_cross_section_mm2(10) == 78
    assert conductor_cross_section_mm2(8) == 50
    assert conductor_mass_grams(10_000, 50, 8_960) == 4_480
    assert conductor_mass_grams(3_333, 33, 2_700) == 296


def test_resistance_margin_is_signed() -> None:
    assert resistance_margin_bp(10_000, 8_333) == 1_667
    assert resistance_margin_bp(10_000, 12_000) == -2_000
    assert resistance_margin_bp(10_000, 10_000) == 0
    assert resistance_margin_bp(0, 8_333) is None


def test_mesh_width_and_interception() -> None:
    assert mesh_width_mm(60_000, 4) == 15_000
    assert mesh_width_mm(10_000, 3) == 3_333
    assert mesh_width_mm(60_000, 0) is None
    assert interception_efficiency_bp(19, 20) == 9_500
    assert interception_efficiency_bp(0, 0) is None


def test_levels_and_geometry_outside_the_model_are_refused() -> None:
    refuses(lambda: rolling_sphere_radius_mm(0))
    refuses(lambda: rolling_sphere_radius_mm(5))
    refuses(lambda: protected_radius_mm(20_000, 20_001))
    refuses(lambda: protected_radius_mm(0, 0))


def test_zero_denominators_and_coefficients_are_refused() -> None:
    refuses(lambda: down_conductor_count(120, 0))
    refuses(lambda: earth_resistance_milliohms(100, 0))
    refuses(lambda: earth_electrode_count_required(33_333, 0))
    refuses(lambda: separation_distance_mm(10_000, 800, 5_000, 0))
    refuses(lambda: separation_distance_mm(10_000, 10_001, 5_000, 10_000))
    refuses(lambda: interception_efficiency_bp(21, 20))
