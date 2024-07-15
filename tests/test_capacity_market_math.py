"""Exact-value and refusal tests for capacity-market arithmetic."""

from solarline.capacity_market_math import (
    availability_deduction_cents,
    availability_rate_bp,
    capacity_needed_for_obligation_w,
    capacity_payment_for_period_cents,
    contracted_capacity_w,
    market_derated_capacity_w,
    net_capacity_revenue_cents,
    obligation_balance_w,
    obligation_coverage_bp,
    penalty_exposure_cents,
    penalty_share_of_revenue_bp,
    remaining_obligation_hours,
    revenue_per_derated_kw_cents,
    stress_event_delivery_bp,
)
from tests.conftest import refuses


def test_derating_and_contracted_share() -> None:
    assert market_derated_capacity_w(100_000, 8_500) == 85_000
    assert market_derated_capacity_w(999, 3_333) == 332
    assert contracted_capacity_w(85_000, 8_000) == 68_000
    assert contracted_capacity_w(85_000, 0) == 0


def test_capacity_needed_for_obligation_rounds_up() -> None:
    assert capacity_needed_for_obligation_w(85_000, 8_500) == 100_000
    assert capacity_needed_for_obligation_w(1_000, 3_333) == 3_001
    assert capacity_needed_for_obligation_w(0, 8_500) == 0


def test_obligation_balance_is_signed() -> None:
    assert obligation_balance_w(90_000, 85_000) == 5_000
    assert obligation_balance_w(80_000, 85_000) == -5_000


def test_coverage_may_exceed_one_hundred_percent() -> None:
    assert obligation_coverage_bp(90_000, 85_000) == 10_588
    assert obligation_coverage_bp(85_000, 85_000) == 10_000
    assert obligation_coverage_bp(100, 0) is None


def test_stress_delivery_and_availability_rates() -> None:
    assert stress_event_delivery_bp(80_000, 85_000) == 9_411
    assert availability_rate_bp(8_600, 8_760) == 9_817
    assert stress_event_delivery_bp(0, 0) is None
    assert availability_rate_bp(0, 0) is None


def test_remaining_obligation_hours() -> None:
    assert remaining_obligation_hours(8_760, 8_000) == 760
    assert remaining_obligation_hours(8_760, 8_760) == 0


def test_period_payment_prorates_the_year() -> None:
    assert capacity_payment_for_period_cents(68_000, 5_000, 365) == 340_000
    assert capacity_payment_for_period_cents(68_000, 5_000, 30) == 27_945
    assert capacity_payment_for_period_cents(68_000, 5_000, 0) == 0


def test_availability_deduction_only_below_threshold() -> None:
    assert availability_deduction_cents(340_000, 9_000, 9_500) == 17_000
    assert availability_deduction_cents(340_000, 9_500, 9_500) == 0
    assert availability_deduction_cents(340_000, 10_000, 9_500) == 0


def test_penalty_exposure_stops_at_the_revenue_cap() -> None:
    assert penalty_exposure_cents(5_000, 20_000, 2_000, 340_000) == 68_000
    assert penalty_exposure_cents(1_000, 20_000, 2_000, 340_000) == 20_000
    assert penalty_exposure_cents(0, 20_000, 2_000, 340_000) == 0


def test_penalty_share_may_exceed_revenue() -> None:
    assert penalty_share_of_revenue_bp(68_000, 340_000) == 2_000
    assert penalty_share_of_revenue_bp(400_000, 340_000) == 11_764
    assert penalty_share_of_revenue_bp(1, 0) is None


def test_net_revenue_and_per_kw_figure() -> None:
    assert net_capacity_revenue_cents(340_000, 68_000, 5_000) == 267_000
    assert net_capacity_revenue_cents(100, 200, 50) == -150
    assert revenue_per_derated_kw_cents(267_000, 85_000) == 3_141
    assert revenue_per_derated_kw_cents(100, 0) is None


def test_factors_outside_bp_are_refused() -> None:
    refuses(lambda: market_derated_capacity_w(100_000, 10_001))
    refuses(lambda: contracted_capacity_w(85_000, -1))
    refuses(lambda: availability_deduction_cents(340_000, 9_000, 10_001))
    refuses(lambda: penalty_exposure_cents(1_000, 20_000, 10_001, 340_000))


def test_zero_derating_and_impossible_windows_are_refused() -> None:
    refuses(lambda: capacity_needed_for_obligation_w(85_000, 0))
    refuses(lambda: remaining_obligation_hours(100, 101))
    refuses(lambda: capacity_payment_for_period_cents(68_000, 5_000, 367))
    refuses(lambda: stress_event_delivery_bp(86_000, 85_000))
    refuses(lambda: availability_rate_bp(8_761, 8_760))


def test_negative_capacity_and_money_are_refused() -> None:
    refuses(lambda: obligation_balance_w(-1, 85_000))
    refuses(lambda: obligation_coverage_bp(90_000, -1))
    refuses(lambda: net_capacity_revenue_cents(340_000, -1, 5_000))
    refuses(lambda: revenue_per_derated_kw_cents(-1, 85_000))
    refuses(lambda: penalty_share_of_revenue_bp(-1, 340_000))
