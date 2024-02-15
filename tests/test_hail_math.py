"""Exact-value and refusal tests for hail impact and claim arithmetic."""

from solarline.hail_math import (
    deductible_after_hail_cents,
    hail_claim_reserve_cents,
    hail_impact_energy_index,
    hail_inspection_sample_modules,
    hail_loss_bp,
    hail_netting_cost_benefit_cents,
    hail_size_class,
    module_hail_rating_margin_bp,
    panel_crack_probability_proxy_bp,
    storm_return_period_years,
    tracker_stow_angle_benefit_bp,
    tracker_stow_time_seconds,
)
from tests.conftest import refuses


def test_impact_index_scales_with_volume_and_speed_squared() -> None:
    assert hail_impact_energy_index(25, 20) == 6_250
    assert hail_impact_energy_index(10, 10) == 100
    assert hail_impact_energy_index(50, 20) == 50_000


def test_no_stone_means_no_impact_however_fast_the_wind() -> None:
    assert hail_impact_energy_index(0, 30) == 0
    assert hail_size_class(0) == "none"


def test_rating_margin_is_signed_around_the_test_diameter() -> None:
    assert module_hail_rating_margin_bp(25, 20) == 2_000
    assert module_hail_rating_margin_bp(25, 25) == 0
    assert module_hail_rating_margin_bp(25, 30) == -2_000


def test_loss_share_and_the_empty_array_unknown() -> None:
    assert hail_loss_bp(30, 200) == 1_500
    assert hail_loss_bp(200, 200) == 10_000
    assert hail_loss_bp(0, 0) is None


def test_stow_benefit_grows_with_angle_to_the_stated_maximum() -> None:
    cases = [(0, 9_000, 0), (45, 8_000, 4_000), (60, 9_000, 6_000), (90, 9_000, 9_000)]
    for angle, maximum, expected in cases:
        assert tracker_stow_angle_benefit_bp(angle, maximum) == expected


def test_claim_reserve_weights_confidence_then_deducts() -> None:
    assert hail_claim_reserve_cents(1_000_000, 8_000, 50_000) == 750_000
    assert hail_claim_reserve_cents(1_000_000, 10_000, 0) == 1_000_000


def test_small_loss_under_a_large_deductible_reserves_negative() -> None:
    assert hail_claim_reserve_cents(100_000, 5_000, 80_000) == -30_000


def test_crack_proxy_passes_half_at_the_rating_and_saturates() -> None:
    assert panel_crack_probability_proxy_bp(0, 25) == 0
    assert panel_crack_probability_proxy_bp(25, 25) == 5_000
    assert panel_crack_probability_proxy_bp(50, 25) == 8_000


def test_netting_benefit_signs_both_ways_over_its_life() -> None:
    assert hail_netting_cost_benefit_cents(200_000, 900_000, 10) == 1_100_000
    assert hail_netting_cost_benefit_cents(50_000, 900_000, 10) == -400_000


def test_return_period_from_the_storm_record() -> None:
    assert storm_return_period_years(5, 50) == 10
    assert storm_return_period_years(3, 50) == 17


def test_no_storm_on_record_leaves_the_period_unknown() -> None:
    assert storm_return_period_years(0, 50) is None
    assert storm_return_period_years(0, 0) is None


def test_percentage_deductible_scales_with_insured_value() -> None:
    assert deductible_after_hail_cents(5_000_000, 200) == 100_000
    assert deductible_after_hail_cents(5_000_000, 0) == 0


def test_inspection_sample_rounds_up_and_honours_the_minimum() -> None:
    assert hail_inspection_sample_modules(1_000, 500, 20) == 50
    assert hail_inspection_sample_modules(100, 500, 20) == 20
    assert hail_inspection_sample_modules(333, 1_000, 0) == 34


def test_stow_time_rounds_partial_seconds_up() -> None:
    assert tracker_stow_time_seconds(60, 30) == 120
    assert tracker_stow_time_seconds(45, 40) == 68
    assert tracker_stow_time_seconds(0, 10) == 0


def test_size_classes_follow_the_reported_bands() -> None:
    expected = {5: "pea", 15: "marble", 25: "quarter", 40: "golf_ball", 60: "giant"}
    for diameter, label in expected.items():
        assert hail_size_class(diameter) == label


def test_out_of_band_readings_are_refused_not_clamped() -> None:
    refuses(lambda: hail_impact_energy_index(151, 20))
    refuses(lambda: hail_impact_energy_index(25, 61))
    refuses(lambda: tracker_stow_angle_benefit_bp(91, 9_000))
    refuses(lambda: hail_size_class(-1))


def test_contradictions_and_bad_shares_are_refused() -> None:
    refuses(lambda: hail_loss_bp(201, 200))
    refuses(lambda: storm_return_period_years(2, 0))
    refuses(lambda: hail_inspection_sample_modules(10, 500, 20))
    refuses(lambda: hail_claim_reserve_cents(100_000, 10_001, 0))


def test_zero_denominators_that_must_exist_are_refused() -> None:
    refuses(lambda: module_hail_rating_margin_bp(0, 20))
    refuses(lambda: panel_crack_probability_proxy_bp(25, 0))
    refuses(lambda: tracker_stow_time_seconds(60, 0))
    refuses(lambda: hail_netting_cost_benefit_cents(100_000, 50_000, 0))
