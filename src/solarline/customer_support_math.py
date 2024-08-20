"""Support desk response, resolution and satisfaction arithmetic.

Tickets, agents and responses are whole counts; response and
resolution times are whole minutes; backlog age is whole hours;
money is integer cents; rates and satisfaction are basis points
(bp, 10_000 bp is 100%), so CSAT arrives already scaled.  Averages
over no tickets are ``None`` (unknown) -- an empty desk has no
response time, fast or slow.  Signed figures keep their sign: a
backlog that shrank says so instead of reporting zero growth.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "agents_needed",
    "average_backlog_age_hours",
    "average_first_response_minutes",
    "backlog_change",
    "backlog_clearance_days",
    "cost_per_ticket_cents",
    "csat_bp",
    "escalation_rate_bp",
    "first_response_sla_bp",
    "reopen_rate_bp",
    "resolution_rate_bp",
    "resolution_time_gap_minutes",
    "tickets_per_agent_milli",
    "weighted_support_score_bp",
]


def average_first_response_minutes(total_first_response_minutes: int, tickets: int) -> int | None:
    """Mean wait for a first human reply, over tickets that got one."""
    validation.require_non_negative("total_first_response_minutes", total_first_response_minutes)
    validation.require_non_negative("tickets", tickets)
    if tickets == 0:
        return None
    return total_first_response_minutes // tickets


def first_response_sla_bp(answered_within_sla: int, tickets: int) -> int | None:
    """Share of tickets first answered inside the response promise."""
    return validation.ratio_bp("answered_within_sla", answered_within_sla, "tickets", tickets)


def resolution_rate_bp(resolved: int, opened: int) -> int | None:
    """Share of opened tickets brought to a resolution."""
    return validation.ratio_bp("resolved", resolved, "opened", opened)


def average_backlog_age_hours(total_age_hours: int, open_tickets: int) -> int | None:
    """Mean age of the tickets still waiting, in whole hours."""
    validation.require_non_negative("total_age_hours", total_age_hours)
    validation.require_non_negative("open_tickets", open_tickets)
    return None if open_tickets == 0 else total_age_hours // open_tickets


def csat_bp(satisfied_responses: int, total_responses: int) -> int | None:
    """Satisfied share of survey responses, reported in bp.

    Unknown when nobody answered the survey; silence is not
    satisfaction and must not be scored as either extreme.
    """
    return validation.ratio_bp(
        "satisfied_responses", satisfied_responses, "total_responses", total_responses
    )


def cost_per_ticket_cents(support_cost_cents: int, tickets: int) -> int | None:
    """Desk running cost spread over tickets handled."""
    validation.require_non_negative("support_cost_cents", support_cost_cents)
    validation.require_non_negative("tickets", tickets)
    if tickets == 0:
        return None
    return support_cost_cents // tickets


def reopen_rate_bp(reopened: int, resolved: int) -> int | None:
    """Share of resolved tickets that came back to life."""
    return validation.ratio_bp("reopened", reopened, "resolved", resolved)


def tickets_per_agent_milli(tickets: int, agents: int) -> int | None:
    """Load per agent in thousandths of a ticket, so part loads show."""
    validation.require_non_negative("tickets", tickets)
    validation.require_non_negative("agents", agents)
    if agents == 0:
        return None
    return tickets * 1_000 // agents


def backlog_change(opened: int, resolved: int) -> int:
    """Signed movement in the queue; negative means it shrank."""
    validation.require_non_negative("opened", opened)
    validation.require_non_negative("resolved", resolved)
    return opened - resolved


def agents_needed(expected_tickets: int, tickets_per_agent: int) -> int:
    """Agents to cover the expected volume, rounded up, never short.

    One agent absorbing more than five hundred tickets in the period
    is a planning error, and the band refuses it as one.
    """
    validation.require_non_negative("expected_tickets", expected_tickets)
    validation.require_positive("tickets_per_agent", tickets_per_agent)
    if tickets_per_agent > 500:
        raise InputError("bad_value", "tickets_per_agent must not exceed 500")
    return validation.ceil_div(expected_tickets, tickets_per_agent)


def resolution_time_gap_minutes(actual_average_minutes: int, target_minutes: int) -> int:
    """Signed distance from the resolution target; positive is slow."""
    validation.require_non_negative("actual_average_minutes", actual_average_minutes)
    validation.require_positive("target_minutes", target_minutes)
    return actual_average_minutes - target_minutes


def escalation_rate_bp(escalated: int, tickets: int) -> int | None:
    """Share of tickets handed up to a specialist tier."""
    return validation.ratio_bp("escalated", escalated, "tickets", tickets)


def weighted_support_score_bp(sla_bp: int, resolution_bp: int, satisfaction_bp: int) -> int:
    """Desk score: satisfaction 40%, response SLA and resolution 30% each."""
    validation.require_bp("sla_bp", sla_bp)
    validation.require_bp("resolution_bp", resolution_bp)
    validation.require_bp("satisfaction_bp", satisfaction_bp)
    return (3 * sla_bp + 3 * resolution_bp + 4 * satisfaction_bp) // 10


def backlog_clearance_days(backlog_tickets: int, resolved_per_day: int) -> int:
    """Days to drain the queue at the stated rate, rounded up.

    A desk resolving nothing a day never drains anything, so that
    rate is refused rather than answered with an invented horizon.
    """
    validation.require_non_negative("backlog_tickets", backlog_tickets)
    validation.require_positive("resolved_per_day", resolved_per_day)
    return validation.ceil_div(backlog_tickets, resolved_per_day)
