"""Exact-value and refusal tests for crew scheduling arithmetic."""

from solarline.workforce_scheduling_math import (
    absence_rate_bp,
    available_crew_minutes,
    backlog_days,
    crew_utilisation_bp,
    crews_needed,
    idle_minutes,
    jobs_per_crew_day_milli,
    labour_cost_per_job_cents,
    overtime_premium_cents,
    overtime_share_bp,
    schedule_adherence_bp,
    travel_share_bp,
    utilisation_gap_bp,
    weighted_roster_score_bp,
)
from tests.conftest import refuses


def test_utilisation_overtime_and_travel_shares() -> None:
    assert crew_utilisation_bp(360, 480) == 7_500
    assert overtime_share_bp(60, 480) == 1_250
    assert travel_share_bp(45, 480) == 937
    assert crew_utilisation_bp(0, 0) is None
    assert overtime_share_bp(0, 0) is None
    assert travel_share_bp(0, 0) is None


def test_jobs_per_crew_day_in_thousandths() -> None:
    assert jobs_per_crew_day_milli(7, 2) == 3_500
    assert jobs_per_crew_day_milli(1, 3) == 333
    assert jobs_per_crew_day_milli(5, 0) is None


def test_backlog_days_rounds_up() -> None:
    assert backlog_days(23, 5) == 5
    assert backlog_days(20, 5) == 4
    assert backlog_days(0, 5) == 0


def test_overtime_premium_is_only_the_extra_part() -> None:
    assert overtime_premium_cents(120, 3_000, 5_000) == 3_000
    assert overtime_premium_cents(30, 1_000, 2_500) == 125
    assert overtime_premium_cents(120, 3_000, 0) == 0


def test_available_minutes_after_expected_absence() -> None:
    assert available_crew_minutes(4, 480, 1_000) == 1_728
    assert available_crew_minutes(4, 480, 10_000) == 0
    assert available_crew_minutes(0, 480, 0) == 0


def test_idle_minutes_are_what_is_left_over() -> None:
    assert idle_minutes(480, 360, 45) == 75
    assert idle_minutes(480, 480, 0) == 0


def test_crews_needed_rounds_up_never_short() -> None:
    assert crews_needed(1_000, 480) == 3
    assert crews_needed(960, 480) == 2
    assert crews_needed(0, 480) == 0


def test_adherence_and_absence_rates() -> None:
    assert schedule_adherence_bp(18, 20) == 9_000
    assert absence_rate_bp(3, 60) == 500
    assert schedule_adherence_bp(0, 0) is None
    assert absence_rate_bp(0, 0) is None


def test_labour_cost_per_job_and_gap() -> None:
    assert labour_cost_per_job_cents(100_001, 3) == 33_333
    assert labour_cost_per_job_cents(50_000, 0) is None
    assert utilisation_gap_bp(7_200, 8_000) == -800
    assert utilisation_gap_bp(8_500, 8_000) == 500


def test_weighted_roster_score_inverts_absence() -> None:
    assert weighted_roster_score_bp(8_000, 9_000, 1_000) == 8_500
    assert weighted_roster_score_bp(10_000, 10_000, 0) == 10_000
    assert weighted_roster_score_bp(0, 0, 10_000) == 0


def test_minutes_contradicting_the_shift_are_refused() -> None:
    refuses(lambda: crew_utilisation_bp(481, 480))
    refuses(lambda: travel_share_bp(481, 480))
    refuses(lambda: idle_minutes(480, 400, 100))
    refuses(lambda: schedule_adherence_bp(21, 20))
    refuses(lambda: absence_rate_bp(61, 60))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: overtime_share_bp(-1, 480))
    refuses(lambda: jobs_per_crew_day_milli(-1, 2))
    refuses(lambda: backlog_days(5, 0))
    refuses(lambda: overtime_premium_cents(60, 3_000, 10_001))
    refuses(lambda: available_crew_minutes(4, 1_441, 0))
    refuses(lambda: available_crew_minutes(4, 0, 0))
    refuses(lambda: crews_needed(100, 0))
    refuses(lambda: labour_cost_per_job_cents(-1, 3))
    refuses(lambda: utilisation_gap_bp(10_001, 0))
    refuses(lambda: weighted_roster_score_bp(8_000, 9_000, -1))
