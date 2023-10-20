"""Exact-value and refusal tests for shading loss arithmetic."""

from solarline.shading_math import (
    annual_shading_loss_wh,
    bypass_diode_substring_loss_wh,
    diffuse_fraction_under_shade_bp,
    effective_shading_loss_bp,
    horizon_angle_obstruction_bp,
    mismatch_loss_bp,
    row_shading_fraction_bp,
    setback_distance_mm,
    shade_adjusted_yield_wh,
    tree_growth_shade_increase_bp_per_year,
)
from tests.conftest import refuses


def test_horizon_obstruction_scales_with_elevation() -> None:
    assert horizon_angle_obstruction_bp(0) == 0
    assert horizon_angle_obstruction_bp(10_000) == 1_111
    assert horizon_angle_obstruction_bp(45_000) == 5_000
    assert horizon_angle_obstruction_bp(90_000) == 10_000


def test_row_shading_counts_only_shadow_beyond_the_gap() -> None:
    assert row_shading_fraction_bp(2_000, 2_000, 2_000) == 0
    assert row_shading_fraction_bp(1_500, 2_000, 2_000) == 0
    assert row_shading_fraction_bp(2_500, 2_000, 2_000) == 2_500
    assert row_shading_fraction_bp(3_000, 2_000, 2_000) == 5_000
    assert row_shading_fraction_bp(6_000, 2_000, 2_000) == 10_000


def test_bypass_diode_loss_steps_in_whole_substrings() -> None:
    assert bypass_diode_substring_loss_wh(900, 3, 0) == 0
    assert bypass_diode_substring_loss_wh(900, 3, 1) == 300
    assert bypass_diode_substring_loss_wh(900, 3, 2) == 600
    assert bypass_diode_substring_loss_wh(900, 3, 3) == 900
    assert bypass_diode_substring_loss_wh(1_000, 3, 1) == 333


def test_mismatch_loss_against_strongest_string() -> None:
    assert mismatch_loss_bp([8_000, 8_000, 8_000]) == 0
    assert mismatch_loss_bp([8_000, 6_000]) == 2_500
    assert mismatch_loss_bp([9_000, 3_000, 6_000]) == 6_666
    assert mismatch_loss_bp([8_000]) == 0
    assert mismatch_loss_bp([0, 0]) is None


def test_annual_shading_loss_in_watt_hours() -> None:
    assert annual_shading_loss_wh(1_000_000, 750) == 75_000
    assert annual_shading_loss_wh(1_000_000, 0) == 0
    assert annual_shading_loss_wh(1_000_000, 10_000) == 1_000_000
    assert annual_shading_loss_wh(999, 3_333) == 332


def test_shade_adjusted_yield_keeps_surviving_fraction() -> None:
    assert shade_adjusted_yield_wh(1_000_000, 750) == 925_000
    assert shade_adjusted_yield_wh(1_000_000, 0) == 1_000_000
    assert shade_adjusted_yield_wh(1_000, 10_000) == 0
    assert shade_adjusted_yield_wh(0, 5_000) == 0


def test_tree_growth_shade_increase_rounds_up_per_year() -> None:
    assert tree_growth_shade_increase_bp_per_year(500, 1_100, 10) == 60
    assert tree_growth_shade_increase_bp_per_year(500, 500, 10) == 0
    assert tree_growth_shade_increase_bp_per_year(0, 100, 3) == 34
    assert tree_growth_shade_increase_bp_per_year(0, 10_000, 1) == 10_000


def test_setback_distance_from_height_and_sun_elevation() -> None:
    assert setback_distance_mm(10_000, 45_000) == 10_000
    assert setback_distance_mm(10_000, 30_000) == 17_320
    assert setback_distance_mm(10_000, 60_000) == 5_773
    assert setback_distance_mm(10_000, 20_000) == 27_474
    assert setback_distance_mm(10_000, 10_000) == 56_713
    assert setback_distance_mm(0, 30_000) == 0


def test_diffuse_fraction_surviving_shade() -> None:
    assert diffuse_fraction_under_shade_bp(150, 1_000) == 1_500
    assert diffuse_fraction_under_shade_bp(0, 1_000) == 0
    assert diffuse_fraction_under_shade_bp(1_000, 1_000) == 10_000
    assert diffuse_fraction_under_shade_bp(0, 0) is None


def test_effective_loss_discounts_diffuse_light() -> None:
    assert effective_shading_loss_bp(10_000, 1_500) == 8_500
    assert effective_shading_loss_bp(5_000, 0) == 5_000
    assert effective_shading_loss_bp(5_000, 10_000) == 0
    assert effective_shading_loss_bp(0, 1_500) == 0


def test_loss_and_adjusted_yield_split_the_unshaded_total() -> None:
    assert annual_shading_loss_wh(2_000_000, 1_250) == 250_000
    assert shade_adjusted_yield_wh(2_000_000, 1_250) == 1_750_000
    total = annual_shading_loss_wh(2_000_000, 1_250)
    total += shade_adjusted_yield_wh(2_000_000, 1_250)
    assert total == 2_000_000


def test_taller_obstructions_need_proportionally_more_setback() -> None:
    assert setback_distance_mm(5_000, 45_000) == 5_000
    assert setback_distance_mm(20_000, 45_000) == 20_000
    assert setback_distance_mm(20_000, 30_000) == 34_641
    assert mismatch_loss_bp([0]) is None
    assert row_shading_fraction_bp(0, 0, 2_000) == 0


def test_negative_shading_inputs_are_refused() -> None:
    refuses(lambda: horizon_angle_obstruction_bp(-1))
    refuses(lambda: row_shading_fraction_bp(-1, 2_000, 2_000))
    refuses(lambda: bypass_diode_substring_loss_wh(-900, 3, 1))
    refuses(lambda: mismatch_loss_bp([8_000, -1]))
    refuses(lambda: annual_shading_loss_wh(-1, 750))
    refuses(lambda: shade_adjusted_yield_wh(1_000, -1))
    refuses(lambda: setback_distance_mm(-10_000, 30_000))
    refuses(lambda: diffuse_fraction_under_shade_bp(-1, 1_000))
    refuses(lambda: effective_shading_loss_bp(-1, 1_500))


def test_impossible_shading_inputs_are_refused() -> None:
    refuses(lambda: horizon_angle_obstruction_bp(90_001))
    refuses(lambda: row_shading_fraction_bp(3_000, 2_000, 0))
    refuses(lambda: bypass_diode_substring_loss_wh(900, 3, 4))
    refuses(lambda: bypass_diode_substring_loss_wh(900, 0, 0))
    refuses(lambda: mismatch_loss_bp([]))
    refuses(lambda: annual_shading_loss_wh(1_000, 10_001))
    refuses(lambda: tree_growth_shade_increase_bp_per_year(1_100, 500, 10))
    refuses(lambda: tree_growth_shade_increase_bp_per_year(500, 1_100, 0))
    refuses(lambda: setback_distance_mm(10_000, 0))
    refuses(lambda: setback_distance_mm(10_000, 90_000))
    refuses(lambda: diffuse_fraction_under_shade_bp(1_001, 1_000))
    refuses(lambda: effective_shading_loss_bp(5_000, 10_001))
