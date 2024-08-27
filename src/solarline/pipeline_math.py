"""Sales pipeline arithmetic: weighted value, velocity and coverage.

Money is integer cents, win probabilities and coverage are basis
points (bp, 10_000 bp is 100%) and cycle lengths are whole days.
Coverage and attainment may exceed 10_000 bp -- a pipeline three
times its target is a real answer, not an error -- while a win rate
above its closed deals is a contradiction and is refused.  Ratios
with an absent denominator return ``None`` (unknown).  Gaps and
changes stay signed, truncating toward zero, so a shortfall against
quota is reported as one.  Deal series arrive as tuples in a fixed
deal order; paired series must line up deal for deal.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "average_cycle_days",
    "average_deal_size_cents",
    "coverage_gap_cents",
    "deals_needed_for_target",
    "forecast_gap_cents",
    "pipeline_ageing_share_bp",
    "pipeline_coverage_bp",
    "quota_attainment_bp",
    "required_pipeline_cents",
    "sales_velocity_cents_per_day",
    "slipped_value_share_bp",
    "velocity_change_bp",
    "weighted_deal_value_cents",
    "weighted_pipeline_value_cents",
    "win_rate_bp",
]


def weighted_deal_value_cents(deal_value_cents: int, win_bp: int) -> int:
    """One deal's value discounted by its probability of closing."""
    validation.require_non_negative("deal_value_cents", deal_value_cents)
    validation.require_bp("win_bp", win_bp)
    return deal_value_cents * win_bp // validation.FULL_BP


def weighted_pipeline_value_cents(
    deal_values_cents: tuple[int, ...], win_bps: tuple[int, ...]
) -> int:
    """Probability-weighted value of the whole open pipeline.

    Each deal is weighted at its own stage probability; a single
    blended rate would hide where the value actually sits.
    """
    if not deal_values_cents:
        raise errors.InputError("bad_value", "deal_values_cents must name at least one deal")
    if len(deal_values_cents) != len(win_bps):
        raise errors.InputError(
            "bad_value", "deal_values_cents and win_bps must cover the same deals"
        )
    total = 0
    for value, win_bp in zip(deal_values_cents, win_bps, strict=True):
        total += weighted_deal_value_cents(value, win_bp)
    return total


def pipeline_coverage_bp(pipeline_cents: int, target_cents: int) -> int | None:
    """Open pipeline against target; above 10_000 bp is over-covered."""
    validation.require_non_negative("pipeline_cents", pipeline_cents)
    validation.require_non_negative("target_cents", target_cents)
    if target_cents == 0:
        return None
    return pipeline_cents * validation.FULL_BP // target_cents


def coverage_gap_cents(pipeline_cents: int, target_cents: int, required_coverage_bp: int) -> int:
    """Signed surplus over the required coverage; negative is short.

    Required coverage is stated in bp of target, so 30_000 bp demands
    a pipeline three times the number it must deliver.
    """
    validation.require_non_negative("pipeline_cents", pipeline_cents)
    validation.require_non_negative("target_cents", target_cents)
    validation.require_non_negative("required_coverage_bp", required_coverage_bp)
    required_cents = target_cents * required_coverage_bp // validation.FULL_BP
    return pipeline_cents - required_cents


def sales_velocity_cents_per_day(
    opportunities: int, average_deal_cents: int, win_bp: int, cycle_days: int
) -> int:
    """Expected revenue per day the pipeline machine produces.

    Opportunities times deal size times win rate, spread over the
    days a deal takes to close: the four levers in one figure.
    """
    validation.require_non_negative("opportunities", opportunities)
    validation.require_non_negative("average_deal_cents", average_deal_cents)
    validation.require_bp("win_bp", win_bp)
    validation.require_positive("cycle_days", cycle_days)
    return opportunities * average_deal_cents * win_bp // (validation.FULL_BP * cycle_days)


def average_deal_size_cents(total_booked_cents: int, deals: int) -> int | None:
    """Booked value per deal; unknown when nothing has closed."""
    validation.require_non_negative("total_booked_cents", total_booked_cents)
    validation.require_non_negative("deals", deals)
    if deals == 0:
        return None
    return total_booked_cents // deals


def win_rate_bp(won_deals: int, closed_deals: int) -> int | None:
    """Share of closed deals won; unknown before anything closes."""
    return validation.ratio_bp("won_deals", won_deals, "closed_deals", closed_deals)


def average_cycle_days(total_cycle_days: int, closed_deals: int) -> int | None:
    """Mean days from open to close over the deals that closed."""
    validation.require_non_negative("total_cycle_days", total_cycle_days)
    validation.require_non_negative("closed_deals", closed_deals)
    if closed_deals == 0:
        return None
    return total_cycle_days // closed_deals


def deals_needed_for_target(target_cents: int, average_deal_cents: int, win_bp: int) -> int:
    """Deals to open for a revenue target, rounded up, never short.

    A zero deal size or win rate can never reach the target and is
    refused rather than answered with an invented deal count.
    """
    validation.require_non_negative("target_cents", target_cents)
    validation.require_positive("average_deal_cents", average_deal_cents)
    validation.require_range("win_bp", win_bp, 1, validation.FULL_BP)
    return validation.ceil_div(target_cents * validation.FULL_BP, average_deal_cents * win_bp)


def pipeline_ageing_share_bp(stale_deals: int, open_deals: int) -> int | None:
    """Share of open deals sitting past their stage-age limit."""
    return validation.ratio_bp("stale_deals", stale_deals, "open_deals", open_deals)


def forecast_gap_cents(forecast_cents: int, quota_cents: int) -> int:
    """Signed forecast against quota; negative is a forecast miss."""
    validation.require_non_negative("forecast_cents", forecast_cents)
    validation.require_non_negative("quota_cents", quota_cents)
    return forecast_cents - quota_cents


def quota_attainment_bp(booked_cents: int, quota_cents: int) -> int | None:
    """Booked against quota; above 10_000 bp is over-attainment."""
    validation.require_non_negative("booked_cents", booked_cents)
    validation.require_non_negative("quota_cents", quota_cents)
    if quota_cents == 0:
        return None
    return booked_cents * validation.FULL_BP // quota_cents


def slipped_value_share_bp(slipped_cents: int, pipeline_cents: int) -> int | None:
    """Share of pipeline value that slipped out of the period."""
    return validation.ratio_bp("slipped_cents", slipped_cents, "pipeline_cents", pipeline_cents)


def required_pipeline_cents(target_cents: int, win_bp: int) -> int:
    """Pipeline value a target demands at a win rate, rounded up."""
    validation.require_non_negative("target_cents", target_cents)
    validation.require_range("win_bp", win_bp, 1, validation.FULL_BP)
    return validation.ceil_div(target_cents * validation.FULL_BP, win_bp)


def velocity_change_bp(current_cents_per_day: int, previous_cents_per_day: int) -> int | None:
    """Signed change in sales velocity against the previous period."""
    validation.require_non_negative("current_cents_per_day", current_cents_per_day)
    validation.require_non_negative("previous_cents_per_day", previous_cents_per_day)
    if previous_cents_per_day == 0:
        return None
    change = current_cents_per_day - previous_cents_per_day
    if change >= 0:
        return change * validation.FULL_BP // previous_cents_per_day
    return -((-change) * validation.FULL_BP // previous_cents_per_day)
