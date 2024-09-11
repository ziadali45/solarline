"""Exact-value and refusal tests for support desk arithmetic."""

from solarline.customer_support_math import (
    agents_needed,
    average_backlog_age_hours,
    average_first_response_minutes,
    backlog_change,
    backlog_clearance_days,
    cost_per_ticket_cents,
    csat_bp,
    escalation_rate_bp,
    first_response_sla_bp,
    reopen_rate_bp,
    resolution_rate_bp,
    resolution_time_gap_minutes,
    tickets_per_agent_milli,
    weighted_support_score_bp,
)
from tests.conftest import refuses


def test_average_first_response_and_sla_share() -> None:
    assert average_first_response_minutes(900, 30) == 30
    assert average_first_response_minutes(100, 3) == 33
    assert average_first_response_minutes(900, 0) is None
    assert first_response_sla_bp(27, 30) == 9_000
    assert first_response_sla_bp(0, 0) is None


def test_resolution_and_reopen_rates() -> None:
    assert resolution_rate_bp(80, 100) == 8_000
    assert reopen_rate_bp(4, 80) == 500
    assert resolution_rate_bp(0, 0) is None
    assert reopen_rate_bp(0, 0) is None


def test_backlog_age_and_csat() -> None:
    assert average_backlog_age_hours(720, 30) == 24
    assert average_backlog_age_hours(720, 0) is None
    assert csat_bp(45, 50) == 9_000
    assert csat_bp(0, 0) is None


def test_cost_per_ticket_and_load_per_agent() -> None:
    assert cost_per_ticket_cents(60_000, 30) == 2_000
    assert cost_per_ticket_cents(60_000, 0) is None
    assert tickets_per_agent_milli(150, 4) == 37_500
    assert tickets_per_agent_milli(1, 3) == 333
    assert tickets_per_agent_milli(150, 0) is None


def test_backlog_change_keeps_its_sign() -> None:
    assert backlog_change(100, 80) == 20
    assert backlog_change(80, 100) == -20
    assert backlog_change(90, 90) == 0


def test_agents_needed_rounds_up() -> None:
    assert agents_needed(950, 200) == 5
    assert agents_needed(800, 200) == 4
    assert agents_needed(0, 200) == 0


def test_resolution_gap_and_escalation_rate() -> None:
    assert resolution_time_gap_minutes(300, 240) == 60
    assert resolution_time_gap_minutes(200, 240) == -40
    assert escalation_rate_bp(6, 100) == 600
    assert escalation_rate_bp(0, 0) is None


def test_weighted_support_score_weights_satisfaction_most() -> None:
    assert weighted_support_score_bp(9_000, 8_000, 10_000) == 9_100
    assert weighted_support_score_bp(0, 0, 10_000) == 4_000
    assert weighted_support_score_bp(10_000, 0, 0) == 3_000


def test_backlog_clearance_days_rounds_up() -> None:
    assert backlog_clearance_days(95, 20) == 5
    assert backlog_clearance_days(80, 20) == 4
    assert backlog_clearance_days(0, 20) == 0


def test_counts_contradicting_totals_are_refused() -> None:
    refuses(lambda: first_response_sla_bp(31, 30))
    refuses(lambda: resolution_rate_bp(101, 100))
    refuses(lambda: csat_bp(51, 50))
    refuses(lambda: reopen_rate_bp(81, 80))
    refuses(lambda: escalation_rate_bp(101, 100))


def test_negative_and_out_of_band_inputs_are_refused() -> None:
    refuses(lambda: average_first_response_minutes(-1, 30))
    refuses(lambda: average_backlog_age_hours(-1, 30))
    refuses(lambda: cost_per_ticket_cents(-1, 30))
    refuses(lambda: tickets_per_agent_milli(-1, 4))
    refuses(lambda: backlog_change(-1, 80))
    refuses(lambda: agents_needed(950, 0))
    refuses(lambda: agents_needed(950, 501))
    refuses(lambda: resolution_time_gap_minutes(300, 0))
    refuses(lambda: weighted_support_score_bp(9_000, 8_000, 10_001))
    refuses(lambda: backlog_clearance_days(95, 0))
