"""Exact-value and refusal tests for design-code snow load arithmetic."""

from solarline.snow_load_design_math import (
    clearance_mm,
    clearance_ratio_bp,
    drift_depth_mm,
    drift_load_grams_per_m2,
    ground_snow_load_grams_per_m2,
    importance_factored_load_grams_per_m2,
    meltwater_litres,
    retained_load_after_melt_grams_per_m2,
    roof_snow_load_grams_per_m2,
    sliding_snow_load_grams_per_m2,
    snow_guard_count,
    snow_shed_grams_per_metre,
    snow_weight_newtons,
    total_snow_mass_grams,
    unbalanced_load_grams_per_m2,
)
from tests.conftest import refuses


def test_ground_load_from_depth_and_density() -> None:
    assert ground_snow_load_grams_per_m2(400, 250) == 100_000
    assert ground_snow_load_grams_per_m2(333, 300) == 99_900
    assert ground_snow_load_grams_per_m2(0, 250) == 0


def test_roof_load_applies_each_factor_in_turn() -> None:
    assert roof_snow_load_grams_per_m2(100_000, 9_000, 11_000, 8_000) == 79_200
    assert roof_snow_load_grams_per_m2(99_999, 3_333, 10_000, 10_000) == 33_329
    assert roof_snow_load_grams_per_m2(100_000, 10_000, 10_000, 10_000) == 100_000


def test_importance_and_drift_factors() -> None:
    assert importance_factored_load_grams_per_m2(79_200, 12_500) == 99_000
    assert drift_load_grams_per_m2(100_000, 25_000) == 250_000
    assert drift_load_grams_per_m2(100_000, 0) == 0


def test_drift_depth_from_load_and_density() -> None:
    assert drift_depth_mm(250_000, 400) == 625
    assert drift_depth_mm(999, 400) == 2
    assert drift_depth_mm(0, 400) == 0


def test_sliding_snow_and_eave_shed() -> None:
    assert sliding_snow_load_grams_per_m2(79_200, 6_000) == 47_520
    assert sliding_snow_load_grams_per_m2(79_200, 0) == 0
    assert snow_shed_grams_per_metre(47_520, 5_000) == 237_600


def test_retained_load_after_melt() -> None:
    assert retained_load_after_melt_grams_per_m2(79_200, 2_500) == 59_400
    assert retained_load_after_melt_grams_per_m2(999, 3_333) == 666
    assert retained_load_after_melt_grams_per_m2(79_200, 10_000) == 0


def test_clearance_above_a_drift_is_signed() -> None:
    assert clearance_mm(900, 625) == 275
    assert clearance_mm(500, 625) == -125
    assert clearance_ratio_bp(900, 625) == 14_400
    assert clearance_ratio_bp(900, 0) is None


def test_total_mass_weight_and_meltwater() -> None:
    assert total_snow_mass_grams(79_200, 200) == 15_840_000
    assert snow_weight_newtons(15_840_000) == 155_390
    assert snow_weight_newtons(999) == 9
    assert meltwater_litres(79_200, 200) == 15_840


def test_snow_guards_round_up_along_the_eave() -> None:
    assert snow_guard_count(30_000, 600) == 50
    assert snow_guard_count(30_001, 600) == 51
    assert snow_guard_count(0, 600) == 0


def test_unbalanced_case_keeps_its_sign() -> None:
    assert unbalanced_load_grams_per_m2(40_000, 90_000) == 50_000
    assert unbalanced_load_grams_per_m2(90_000, 40_000) == -50_000
    assert unbalanced_load_grams_per_m2(40_000, 40_000) == 0
    assert meltwater_litres(0, 200) == 0
    assert total_snow_mass_grams(79_200, 0) == 0


def test_factors_beyond_code_bands_are_refused() -> None:
    refuses(lambda: roof_snow_load_grams_per_m2(1, 15_001, 10_000, 10_000))
    refuses(lambda: importance_factored_load_grams_per_m2(1, 20_001))
    refuses(lambda: drift_load_grams_per_m2(1, 40_001))
    refuses(lambda: sliding_snow_load_grams_per_m2(1, 10_001))
    refuses(lambda: retained_load_after_melt_grams_per_m2(1, -1))


def test_negative_and_zero_density_inputs_are_refused() -> None:
    refuses(lambda: ground_snow_load_grams_per_m2(-1, 250))
    refuses(lambda: drift_depth_mm(250_000, 0))
    refuses(lambda: snow_guard_count(30_000, 0))
    refuses(lambda: clearance_mm(-1, 625))
    refuses(lambda: snow_weight_newtons(-1))
