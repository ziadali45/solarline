"""Exact-value and refusal tests for asset lifecycle arithmetic."""

from solarline.asset_lifecycle_math import (
    annual_depreciation_cents,
    capacity_retention_bp,
    degraded_capacity_w,
    end_of_life_year,
    life_consumed_bp,
    lifecycle_cost_cents,
    maintenance_cost_per_year_cents,
    remaining_useful_life_days,
    replacement_funding_gap_cents,
    replacement_funding_progress_bp,
    replacement_reserve_per_year_cents,
    residual_value_cents,
    straight_line_book_value_cents,
    warranty_coverage_bp,
    warranty_remaining_days,
)
from tests.conftest import refuses


def test_remaining_life_goes_negative_when_overdue() -> None:
    assert remaining_useful_life_days(9_125, 3_650) == 5_475
    assert remaining_useful_life_days(3_650, 4_000) == -350
    assert remaining_useful_life_days(3_650, 3_650) == 0


def test_life_consumed_may_exceed_full() -> None:
    assert life_consumed_bp(3_650, 9_125) == 4_000
    assert life_consumed_bp(4_000, 3_650) == 10_958
    assert life_consumed_bp(0, 9_125) == 0


def test_residual_value_is_a_share_of_cost() -> None:
    assert residual_value_cents(1_000_000, 1_000) == 100_000
    assert residual_value_cents(999, 3_333) == 332
    assert residual_value_cents(1_000_000, 0) == 0


def test_book_value_depreciates_evenly_to_residual() -> None:
    assert straight_line_book_value_cents(1_000_000, 100_000, 1_825, 9_125) == 820_000
    assert straight_line_book_value_cents(1_000_000, 100_000, 0, 9_125) == 1_000_000
    assert straight_line_book_value_cents(1_000_000, 100_000, 9_125, 9_125) == 100_000


def test_annual_depreciation_excludes_residual() -> None:
    assert annual_depreciation_cents(1_000_000, 100_000, 25) == 36_000
    assert annual_depreciation_cents(100_001, 0, 3) == 33_333
    assert annual_depreciation_cents(100_000, 100_000, 10) == 0


def test_replacement_reserve_rounds_up_never_short() -> None:
    assert replacement_reserve_per_year_cents(1_200_000, 100_000, 10) == 110_000
    assert replacement_reserve_per_year_cents(100_001, 0, 3) == 33_334
    assert replacement_reserve_per_year_cents(100_000, 100_000, 5) == 0


def test_funding_gap_is_signed() -> None:
    assert replacement_funding_gap_cents(1_100_000, 800_000) == 300_000
    assert replacement_funding_gap_cents(1_100_000, 1_200_000) == -100_000
    assert replacement_funding_gap_cents(1_100_000, 1_100_000) == 0


def test_funding_progress_may_exceed_full_and_unknown() -> None:
    assert replacement_funding_progress_bp(800_000, 1_100_000) == 7_272
    assert replacement_funding_progress_bp(1_200_000, 1_000_000) == 12_000
    assert replacement_funding_progress_bp(800_000, 0) is None


def test_warranty_remaining_goes_negative_when_expired() -> None:
    assert warranty_remaining_days(3_650, 1_000) == 2_650
    assert warranty_remaining_days(3_650, 4_000) == -350
    assert warranty_remaining_days(3_650, 3_650) == 0


def test_warranty_coverage_signed_and_truncating() -> None:
    assert warranty_coverage_bp(1_000, 3_650) == 7_260
    assert warranty_coverage_bp(4_000, 3_650) == -958
    assert warranty_coverage_bp(0, 3_650) == 10_000
    assert warranty_coverage_bp(3_650, 3_650) == 0


def test_degraded_capacity_compounds_year_by_year() -> None:
    assert degraded_capacity_w(10_000, 50, 2) == 9_900
    assert degraded_capacity_w(10_000, 50, 1) == 9_950
    assert degraded_capacity_w(10_000, 50, 0) == 10_000
    assert degraded_capacity_w(10_000, 10_000, 1) == 0


def test_capacity_retention_and_unknown() -> None:
    assert capacity_retention_bp(9_900, 10_000) == 9_900
    assert capacity_retention_bp(10_000, 10_000) == 10_000
    assert capacity_retention_bp(0, 0) is None


def test_maintenance_per_year_unknown_in_first_year() -> None:
    assert maintenance_cost_per_year_cents(250_000, 5) == 50_000
    assert maintenance_cost_per_year_cents(100_001, 3) == 33_333
    assert maintenance_cost_per_year_cents(250_000, 0) is None


def test_lifecycle_cost_signed_after_residual() -> None:
    assert lifecycle_cost_cents(1_000_000, 250_000, 50_000, 100_000) == 1_200_000
    assert lifecycle_cost_cents(100_000, 0, 0, 150_000) == -50_000
    assert lifecycle_cost_cents(100_000, 0, 0, 100_000) == 0


def test_end_of_life_year() -> None:
    assert end_of_life_year(2027, 25) == 2052
    assert end_of_life_year(2027, 1) == 2028


def test_residual_above_cost_is_refused() -> None:
    refuses(lambda: straight_line_book_value_cents(100_000, 100_001, 0, 3_650))
    refuses(lambda: annual_depreciation_cents(100_000, 100_001, 10))
    refuses(lambda: replacement_reserve_per_year_cents(100_000, 100_001, 5))


def test_book_value_past_depreciable_life_is_refused() -> None:
    refuses(lambda: straight_line_book_value_cents(1_000_000, 100_000, 9_126, 9_125))
    refuses(lambda: straight_line_book_value_cents(1_000_000, 100_000, 0, 0))


def test_non_positive_lives_and_terms_are_refused() -> None:
    refuses(lambda: remaining_useful_life_days(0, 0))
    refuses(lambda: life_consumed_bp(0, 0))
    refuses(lambda: annual_depreciation_cents(100_000, 0, 0))
    refuses(lambda: replacement_reserve_per_year_cents(100_000, 0, 0))
    refuses(lambda: warranty_remaining_days(0, 0))
    refuses(lambda: warranty_coverage_bp(0, 0))
    refuses(lambda: end_of_life_year(2027, 0))


def test_impossible_asset_inputs_are_refused() -> None:
    refuses(lambda: capacity_retention_bp(10_001, 10_000))
    refuses(lambda: residual_value_cents(1_000_000, 10_001))
    refuses(lambda: degraded_capacity_w(10_000, 10_001, 1))
    refuses(lambda: degraded_capacity_w(-1, 50, 1))
    refuses(lambda: lifecycle_cost_cents(100_000, -1, 0, 0))
    refuses(lambda: end_of_life_year(1899, 25))
    refuses(lambda: maintenance_cost_per_year_cents(-1, 5))
