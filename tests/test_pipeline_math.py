"""Exact-value and refusal tests for sales pipeline arithmetic."""

from solarline.pipeline_math import (
    average_cycle_days,
    average_deal_size_cents,
    coverage_gap_cents,
    deals_needed_for_target,
    forecast_gap_cents,
    pipeline_ageing_share_bp,
    pipeline_coverage_bp,
    quota_attainment_bp,
    required_pipeline_cents,
    sales_velocity_cents_per_day,
    slipped_value_share_bp,
    velocity_change_bp,
    weighted_deal_value_cents,
    weighted_pipeline_value_cents,
    win_rate_bp,
)
from tests.conftest import refuses


def test_weighted_deal_value_discounts_by_win_odds() -> None:
    assert weighted_deal_value_cents(1_000_000, 3_000) == 300_000
    assert weighted_deal_value_cents(999, 3_333) == 332
    assert weighted_deal_value_cents(1_000_000, 0) == 0


def test_weighted_pipeline_weights_each_deal_at_its_stage() -> None:
    assert weighted_pipeline_value_cents((1_000_000, 500_000), (3_000, 6_000)) == 600_000
    assert weighted_pipeline_value_cents((1_000_000,), (10_000,)) == 1_000_000
    assert weighted_pipeline_value_cents((0, 0), (5_000, 5_000)) == 0


def test_coverage_may_exceed_full_and_unknown_without_target() -> None:
    assert pipeline_coverage_bp(3_000_000, 1_000_000) == 30_000
    assert pipeline_coverage_bp(500_000, 1_000_000) == 5_000
    assert pipeline_coverage_bp(0, 1_000_000) == 0
    assert pipeline_coverage_bp(3_000_000, 0) is None


def test_coverage_gap_is_signed_against_required_multiple() -> None:
    assert coverage_gap_cents(2_500_000, 1_000_000, 30_000) == -500_000
    assert coverage_gap_cents(3_500_000, 1_000_000, 30_000) == 500_000
    assert coverage_gap_cents(3_000_000, 1_000_000, 30_000) == 0


def test_sales_velocity_combines_the_four_levers() -> None:
    assert sales_velocity_cents_per_day(20, 500_000, 2_500, 50) == 50_000
    assert sales_velocity_cents_per_day(20, 500_000, 2_500, 25) == 100_000
    assert sales_velocity_cents_per_day(0, 500_000, 2_500, 50) == 0


def test_average_deal_size_and_unknown() -> None:
    assert average_deal_size_cents(2_000_000, 8) == 250_000
    assert average_deal_size_cents(100_001, 3) == 33_333
    assert average_deal_size_cents(2_000_000, 0) is None


def test_win_rate_and_unknown_before_closing() -> None:
    assert win_rate_bp(30, 120) == 2_500
    assert win_rate_bp(120, 120) == 10_000
    assert win_rate_bp(0, 0) is None


def test_average_cycle_days_and_unknown() -> None:
    assert average_cycle_days(900, 30) == 30
    assert average_cycle_days(901, 30) == 30
    assert average_cycle_days(900, 0) is None


def test_deals_needed_rounds_up_never_short() -> None:
    assert deals_needed_for_target(1_000_000, 250_000, 5_000) == 8
    assert deals_needed_for_target(1_000_001, 250_000, 5_000) == 9
    assert deals_needed_for_target(0, 250_000, 5_000) == 0


def test_pipeline_ageing_share() -> None:
    assert pipeline_ageing_share_bp(15, 60) == 2_500
    assert pipeline_ageing_share_bp(0, 60) == 0
    assert pipeline_ageing_share_bp(0, 0) is None


def test_forecast_gap_is_signed() -> None:
    assert forecast_gap_cents(900_000, 1_000_000) == -100_000
    assert forecast_gap_cents(1_100_000, 1_000_000) == 100_000
    assert forecast_gap_cents(1_000_000, 1_000_000) == 0


def test_quota_attainment_may_exceed_full() -> None:
    assert quota_attainment_bp(1_200_000, 1_000_000) == 12_000
    assert quota_attainment_bp(800_000, 1_000_000) == 8_000
    assert quota_attainment_bp(1_200_000, 0) is None


def test_slipped_value_share() -> None:
    assert slipped_value_share_bp(200_000, 2_000_000) == 1_000
    assert slipped_value_share_bp(0, 2_000_000) == 0
    assert slipped_value_share_bp(0, 0) is None


def test_required_pipeline_rounds_up() -> None:
    assert required_pipeline_cents(1_000_000, 2_500) == 4_000_000
    assert required_pipeline_cents(100, 3_333) == 301
    assert required_pipeline_cents(0, 2_500) == 0


def test_velocity_change_signed_and_unknown() -> None:
    assert velocity_change_bp(60_000, 50_000) == 2_000
    assert velocity_change_bp(40_000, 50_000) == -2_000
    assert velocity_change_bp(49_999, 50_000) == 0
    assert velocity_change_bp(60_000, 0) is None


def test_mismatched_or_empty_deal_series_are_refused() -> None:
    refuses(lambda: weighted_pipeline_value_cents((1_000_000,), (3_000, 6_000)))
    refuses(lambda: weighted_pipeline_value_cents((), ()))
    refuses(lambda: weighted_pipeline_value_cents((1_000_000,), (10_001,)))
    refuses(lambda: weighted_pipeline_value_cents((-1,), (3_000,)))


def test_impossible_pipeline_inputs_are_refused() -> None:
    refuses(lambda: win_rate_bp(121, 120))
    refuses(lambda: pipeline_ageing_share_bp(61, 60))
    refuses(lambda: slipped_value_share_bp(2_000_001, 2_000_000))
    refuses(lambda: weighted_deal_value_cents(1_000, 10_001))
    refuses(lambda: sales_velocity_cents_per_day(20, 500_000, 2_500, 0))
    refuses(lambda: coverage_gap_cents(1_000, 1_000, -1))


def test_unreachable_targets_are_refused() -> None:
    refuses(lambda: deals_needed_for_target(1_000_000, 0, 5_000))
    refuses(lambda: deals_needed_for_target(1_000_000, 250_000, 0))
    refuses(lambda: required_pipeline_cents(1_000_000, 0))
    refuses(lambda: required_pipeline_cents(1_000_000, 10_001))


def test_negative_pipeline_money_is_refused() -> None:
    refuses(lambda: pipeline_coverage_bp(-1, 1_000_000))
    refuses(lambda: forecast_gap_cents(900_000, -1))
    refuses(lambda: quota_attainment_bp(-1, 1_000_000))
    refuses(lambda: velocity_change_bp(-1, 50_000))
