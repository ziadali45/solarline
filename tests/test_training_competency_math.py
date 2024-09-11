"""Exact-value and refusal tests for training and competency arithmetic."""

from solarline.training_competency_math import (
    average_score_bp,
    certificates_expiring_share_bp,
    competency_gap_count,
    coverage_gap_bp,
    days_to_expiry,
    overdue_certificate_share_bp,
    pass_rate_bp,
    qualified_share_bp,
    refresher_days_needed,
    refresher_load_minutes,
    sessions_needed,
    skill_coverage_bp,
    training_cost_per_learner_cents,
    weighted_competency_score_bp,
)
from tests.conftest import refuses


def test_pass_rate_and_qualified_share() -> None:
    assert pass_rate_bp(45, 50) == 9_000
    assert qualified_share_bp(36, 40) == 9_000
    assert pass_rate_bp(0, 0) is None
    assert qualified_share_bp(0, 0) is None


def test_expiring_and_overdue_certificate_shares() -> None:
    assert certificates_expiring_share_bp(20, 200) == 1_000
    assert overdue_certificate_share_bp(10, 200) == 500
    assert certificates_expiring_share_bp(0, 0) is None
    assert overdue_certificate_share_bp(0, 0) is None


def test_days_to_expiry_keeps_its_sign() -> None:
    assert days_to_expiry(400, 365) == 35
    assert days_to_expiry(300, 365) == -65
    assert days_to_expiry(365, 365) == 0


def test_skill_coverage_and_gap_count() -> None:
    assert skill_coverage_bp(18, 24) == 7_500
    assert skill_coverage_bp(0, 0) is None
    assert competency_gap_count(24, 18) == 6
    assert competency_gap_count(24, 30) == -6


def test_refresher_load_and_days_needed() -> None:
    assert refresher_load_minutes(30, 90) == 2_700
    assert refresher_days_needed(2_700, 360) == 8
    assert refresher_days_needed(2_880, 360) == 8
    assert refresher_days_needed(0, 360) == 0


def test_training_cost_per_learner() -> None:
    assert training_cost_per_learner_cents(90_000, 30) == 3_000
    assert training_cost_per_learner_cents(1_000, 3) == 333
    assert training_cost_per_learner_cents(90_000, 0) is None


def test_sessions_needed_rounds_up() -> None:
    assert sessions_needed(95, 20) == 5
    assert sessions_needed(80, 20) == 4
    assert sessions_needed(0, 20) == 0


def test_average_score_from_summed_bp() -> None:
    assert average_score_bp(25_500, 3) == 8_500
    assert average_score_bp(10_000, 3) == 3_333
    assert average_score_bp(0, 0) is None


def test_coverage_gap_and_weighted_score() -> None:
    assert coverage_gap_bp(7_500, 9_000) == -1_500
    assert coverage_gap_bp(9_500, 9_000) == 500
    assert weighted_competency_score_bp(8_000, 9_000, 7_000) == 8_000
    assert weighted_competency_score_bp(0, 0, 0) == 0
    assert weighted_competency_score_bp(10_000, 10_000, 10_000) == 10_000


def test_counts_contradicting_totals_are_refused() -> None:
    refuses(lambda: pass_rate_bp(51, 50))
    refuses(lambda: certificates_expiring_share_bp(201, 200))
    refuses(lambda: skill_coverage_bp(25, 24))
    refuses(lambda: overdue_certificate_share_bp(201, 200))
    refuses(lambda: qualified_share_bp(41, 40))
    refuses(lambda: average_score_bp(30_001, 3))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: days_to_expiry(-1, 365))
    refuses(lambda: refresher_load_minutes(-1, 90))
    refuses(lambda: competency_gap_count(-1, 18))
    refuses(lambda: training_cost_per_learner_cents(-1, 30))
    refuses(lambda: sessions_needed(95, 0))
    refuses(lambda: sessions_needed(95, 501))
    refuses(lambda: average_score_bp(-1, 3))
    refuses(lambda: coverage_gap_bp(10_001, 9_000))
    refuses(lambda: refresher_days_needed(2_700, 0))
    refuses(lambda: weighted_competency_score_bp(8_000, 9_000, -1))
