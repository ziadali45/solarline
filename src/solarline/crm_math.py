"""CRM lead scoring, conversion and funnel arithmetic, in exact integers.

Money is integer cents, scores and rates are basis points (bp,
10_000 bp is 100%) and counts are whole leads or customers.  Division
truncates toward zero, including signed results, so a loss or a
shortfall is never rounded away from the party reporting it.  A rate
whose denominator is absent -- no leads, no customers, no spend --
returns ``None`` (unknown) instead of inventing a zero.  Counts that
contradict their total (more converted than leads) are refused with a
typed error, never clamped to fit.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "campaign_roi_bp",
    "conversion_rate_bp",
    "cost_per_acquisition_cents",
    "cost_per_lead_cents",
    "expected_value_from_leads_cents",
    "funnel_dropoff_bp",
    "funnel_stage_conversion_bp",
    "lead_score_bp",
    "lead_value_cents",
    "leads_needed_for_target",
    "net_lead_growth",
    "qualification_gap_bp",
    "response_sla_rate_bp",
    "retention_rate_bp",
    "stale_lead_share_bp",
]


def lead_score_bp(engagement_bp: int, fit_bp: int, recency_bp: int) -> int:
    """Weighted lead score: engagement half, fit 30%, recency 20%.

    The weights are the stated premise of the score; a caller wanting
    different weights is asking for a different score, not this one.
    """
    validation.require_bp("engagement_bp", engagement_bp)
    validation.require_bp("fit_bp", fit_bp)
    validation.require_bp("recency_bp", recency_bp)
    return (5 * engagement_bp + 3 * fit_bp + 2 * recency_bp) // 10


def qualification_gap_bp(score_bp: int, threshold_bp: int) -> int:
    """Signed distance from the qualification bar; negative is short."""
    validation.require_bp("score_bp", score_bp)
    validation.require_bp("threshold_bp", threshold_bp)
    return score_bp - threshold_bp


def conversion_rate_bp(converted: int, leads: int) -> int | None:
    """Share of leads that became customers; unknown with no leads."""
    return validation.ratio_bp("converted", converted, "leads", leads)


def funnel_stage_conversion_bp(advanced: int, entered: int) -> int | None:
    """Share of entrants reaching the next funnel stage."""
    return validation.ratio_bp("advanced", advanced, "entered", entered)


def funnel_dropoff_bp(advanced: int, entered: int) -> int | None:
    """Share of entrants lost at a stage; the complement of advancing."""
    validation.require_non_negative("advanced", advanced)
    validation.require_non_negative("entered", entered)
    if advanced > entered:
        raise InputError("bad_value", "advanced must not exceed entered")
    if entered == 0:
        return None
    return (entered - advanced) * validation.FULL_BP // entered


def cost_per_lead_cents(spend_cents: int, leads: int) -> int | None:
    """Acquisition spend spread over leads; unknown with no leads."""
    validation.require_non_negative("spend_cents", spend_cents)
    validation.require_non_negative("leads", leads)
    if leads == 0:
        return None
    return spend_cents // leads


def cost_per_acquisition_cents(spend_cents: int, customers: int) -> int | None:
    """Acquisition spend spread over customers won, not leads touched."""
    validation.require_non_negative("spend_cents", spend_cents)
    validation.require_non_negative("customers", customers)
    if customers == 0:
        return None
    return spend_cents // customers


def lead_value_cents(deal_value_cents: int, conversion_bp: int) -> int:
    """Expected worth of one lead: deal value at its conversion odds."""
    validation.require_non_negative("deal_value_cents", deal_value_cents)
    validation.require_bp("conversion_bp", conversion_bp)
    return deal_value_cents * conversion_bp // validation.FULL_BP


def expected_value_from_leads_cents(leads: int, average_deal_cents: int, conversion_bp: int) -> int:
    """Expected revenue from a batch of leads at one conversion rate."""
    validation.require_non_negative("leads", leads)
    validation.require_non_negative("average_deal_cents", average_deal_cents)
    validation.require_bp("conversion_bp", conversion_bp)
    return leads * average_deal_cents * conversion_bp // validation.FULL_BP


def response_sla_rate_bp(responded_in_sla: int, leads: int) -> int | None:
    """Share of leads first answered inside the response-time SLA."""
    return validation.ratio_bp("responded_in_sla", responded_in_sla, "leads", leads)


def stale_lead_share_bp(stale_leads: int, leads: int) -> int | None:
    """Share of the lead pool gone stale without a follow-up."""
    return validation.ratio_bp("stale_leads", stale_leads, "leads", leads)


def leads_needed_for_target(target_customers: int, conversion_bp: int) -> int:
    """Leads to work for a customer target, rounded up, never short.

    A zero conversion rate can never reach a target, so it is refused
    rather than answered with an invented lead count.
    """
    validation.require_non_negative("target_customers", target_customers)
    validation.require_range("conversion_bp", conversion_bp, 1, validation.FULL_BP)
    return validation.ceil_div(target_customers * validation.FULL_BP, conversion_bp)


def retention_rate_bp(retained_customers: int, starting_customers: int) -> int | None:
    """Share of the starting customer base still present at period end."""
    return validation.ratio_bp(
        "retained_customers", retained_customers, "starting_customers", starting_customers
    )


def net_lead_growth(new_leads: int, lost_leads: int) -> int:
    """Signed change in the lead pool; a shrinking pool says so."""
    validation.require_non_negative("new_leads", new_leads)
    validation.require_non_negative("lost_leads", lost_leads)
    return new_leads - lost_leads


def campaign_roi_bp(revenue_cents: int, spend_cents: int) -> int | None:
    """Signed return on campaign spend; unknown when nothing was spent.

    Negative means the campaign returned less than it cost, kept
    signed rather than floored at a flattering zero.
    """
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("spend_cents", spend_cents)
    if spend_cents == 0:
        return None
    gain = revenue_cents - spend_cents
    if gain >= 0:
        return gain * validation.FULL_BP // spend_cents
    return -((-gain) * validation.FULL_BP // spend_cents)
