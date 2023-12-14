"""Exact-value and refusal tests for availability guarantee arithmetic."""

from solarline.availability_guarantee_math import (
    availability_bonus_cents,
    availability_trend_bp,
    availability_true_up_cents,
    cure_period_days,
    excused_downtime_adjustment_bp,
    force_majeure_exclusion_minutes,
    grid_outage_carve_out_bp,
    guarantee_reserve_cents,
    guaranteed_availability_shortfall_bp,
    liquidated_damages_cap_cents,
    measurement_period_weighting_bp,
    termination_threshold_distance_bp,
)
from tests.conftest import refuses


def test_shortfall_signed_against_guarantee() -> None:
    assert guaranteed_availability_shortfall_bp(9_800, 9_500) == 300
    assert guaranteed_availability_shortfall_bp(9_800, 9_900) == -100
    refuses(lambda: guaranteed_availability_shortfall_bp(10_001, 9_500))


def test_excused_downtime_leaves_chargeable_total() -> None:
    assert excused_downtime_adjustment_bp(10_000, 500, 200) == 9_700
    assert excused_downtime_adjustment_bp(0, 0, 0) is None
    refuses(lambda: excused_downtime_adjustment_bp(10_000, 500, 501))
    refuses(lambda: excused_downtime_adjustment_bp(400, 500, 0))


def test_liquidated_damages_stop_at_cap() -> None:
    assert liquidated_damages_cap_cents(100, 100, 20_000) == 10_000
    assert liquidated_damages_cap_cents(300, 100, 20_000) == 20_000
    assert liquidated_damages_cap_cents(-50, 100, 20_000) == 0
    refuses(lambda: liquidated_damages_cap_cents(10_001, 100, 20_000))


def test_availability_bonus_only_above_guarantee_capped() -> None:
    assert availability_bonus_cents(9_850, 9_800, 200, 15_000) == 10_000
    assert availability_bonus_cents(9_900, 9_800, 200, 15_000) == 15_000
    assert availability_bonus_cents(9_700, 9_800, 200, 15_000) == 0
    refuses(lambda: availability_bonus_cents(9_900, 9_800, 0, 15_000))


def test_measurement_periods_weighted_by_days() -> None:
    assert measurement_period_weighting_bp(9_800, 30, 9_400, 10) == 9_700
    assert measurement_period_weighting_bp(9_800, 0, 9_400, 0) is None
    refuses(lambda: measurement_period_weighting_bp(10_001, 30, 9_400, 10))


def test_force_majeure_excluded_once_only() -> None:
    assert force_majeure_exclusion_minutes(1_000, 400, 100) == 700
    assert force_majeure_exclusion_minutes(1_000, 0, 0) == 1_000
    refuses(lambda: force_majeure_exclusion_minutes(300, 400, 0))
    refuses(lambda: force_majeure_exclusion_minutes(1_000, 400, 401))


def test_grid_outage_carves_out_both_sides() -> None:
    assert grid_outage_carve_out_bp(10_000, 500, 300) == 9_793
    assert grid_outage_carve_out_bp(500, 500, 500) is None
    refuses(lambda: grid_outage_carve_out_bp(10_000, 500, 501))


def test_true_up_signed_between_estimate_and_final() -> None:
    assert availability_true_up_cents(80_000, 95_000) == 15_000
    assert availability_true_up_cents(80_000, 65_000) == -15_000
    refuses(lambda: availability_true_up_cents(-1, 0))


def test_guarantee_reserve_pro_rated_by_months() -> None:
    assert guarantee_reserve_cents(1_200_000, 1_000, 6) == 60_000
    assert guarantee_reserve_cents(1, 1, 1) == 1
    refuses(lambda: guarantee_reserve_cents(1_200_000, 1_000, 13))
    refuses(lambda: guarantee_reserve_cents(1_200_000, 1_000, 0))


def test_cure_period_rounds_part_days_up() -> None:
    assert cure_period_days(300, 40) == 8
    assert cure_period_days(320, 40) == 8
    assert cure_period_days(0, 40) == 0
    assert cure_period_days(-100, 40) == 0
    refuses(lambda: cure_period_days(300, 0))


def test_termination_distance_signed() -> None:
    assert termination_threshold_distance_bp(9_200, 9_000) == 200
    assert termination_threshold_distance_bp(8_800, 9_000) == -200
    refuses(lambda: termination_threshold_distance_bp(9_200, 10_001))


def test_availability_trend_per_period_signed() -> None:
    assert availability_trend_bp(9_600, 9_800, 4) == -50
    assert availability_trend_bp(9_900, 9_700, 2) == 100
    refuses(lambda: availability_trend_bp(9_600, 9_800, 0))


def test_meeting_the_guarantee_exactly() -> None:
    assert guaranteed_availability_shortfall_bp(9_800, 9_800) == 0
    assert liquidated_damages_cap_cents(0, 100, 20_000) == 0
    assert availability_bonus_cents(9_800, 9_800, 200, 15_000) == 0
    assert termination_threshold_distance_bp(9_000, 9_000) == 0


def test_excusing_all_downtime_restores_full_availability() -> None:
    assert excused_downtime_adjustment_bp(10_000, 500, 500) == 10_000
    assert force_majeure_exclusion_minutes(500, 500, 0) == 0
    assert grid_outage_carve_out_bp(10_000, 500, 0) == 9_500


def test_caps_met_exactly_are_paid_in_full() -> None:
    assert liquidated_damages_cap_cents(200, 100, 20_000) == 20_000
    assert availability_bonus_cents(9_875, 9_800, 200, 15_000) == 15_000
    assert availability_true_up_cents(50_000, 50_000) == 0


def test_single_period_and_full_year_reserve() -> None:
    assert measurement_period_weighting_bp(9_600, 31, 9_900, 0) == 9_600
    assert guarantee_reserve_cents(1_200_000, 1_000, 12) == 120_000
    assert availability_trend_bp(9_700, 9_700, 6) == 0
