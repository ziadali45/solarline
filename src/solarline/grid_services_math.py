"""Grid services arithmetic: frequency response, capacity and ancillary markets.

Money is integer cents, committed and delivered power is watts (W), energy is
watt-hours (Wh), frequency deviation is millihertz and ratios are integer
basis points (bp, where ``FULL_BP`` is 100%). All arithmetic is exact integer
arithmetic; where a division cannot be exact the rounding direction is stated
in the function docstring. Revenue floors, so a fraction of a cent is never
claimed as earned, while penalties and required headroom round up, so a
fraction owed or needed is never dropped. A ratio whose denominator is absent
returns ``None`` -- unknown -- rather than a fabricated zero. Net revenue,
qualification margin and droop response stay signed: penalties exceeding
revenue, capacity below a market minimum and a frequency fall calling for
injection are real outcomes, not errors to clamp away. Performance may exceed
100% when more is delivered than committed.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "ancillary_energy_revenue_cents",
    "availability_payment_cents",
    "capacity_market_revenue_cents",
    "derating_adjusted_capacity_w",
    "droop_response_w",
    "frequency_response_revenue_cents",
    "net_grid_services_revenue_cents",
    "net_revenue_per_kw_cents",
    "penalty_share_bp",
    "performance_factor_bp",
    "qualification_margin_w",
    "required_headroom_w",
    "response_energy_wh",
    "shortfall_penalty_cents",
    "stacking_revenue_cents",
    "state_of_charge_needed_bp",
]


def frequency_response_revenue_cents(
    committed_w: int, rate_cents_per_kw_hour: int, hours: int
) -> int:
    """Availability revenue for committed response over stated hours, floored."""
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("rate_cents_per_kw_hour", rate_cents_per_kw_hour)
    validation.require_non_negative("hours", hours)
    return committed_w * rate_cents_per_kw_hour * hours // 1_000


def capacity_market_revenue_cents(
    committed_w: int, rate_cents_per_kw_month: int, months: int
) -> int:
    """Capacity market revenue over a contract of whole months, floored."""
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("rate_cents_per_kw_month", rate_cents_per_kw_month)
    validation.require_range("months", months, 1, 60)
    return committed_w * rate_cents_per_kw_month * months // 1_000


def ancillary_energy_revenue_cents(delivered_wh: int, price_cents_per_kwh: int) -> int:
    """Energy revenue for ancillary delivery, floored to whole cents."""
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return delivered_wh * price_cents_per_kwh // 1_000


def availability_payment_cents(
    available_w: int, contracted_w: int, full_payment_cents: int
) -> int | None:
    """Pro-rata availability payment, floored; unknown with no contract.

    Being available beyond the contracted capacity is a contradiction in a
    pro-rata claim and is refused, not quietly paid above the full amount.
    """
    validation.require_non_negative("available_w", available_w)
    validation.require_non_negative("contracted_w", contracted_w)
    validation.require_non_negative("full_payment_cents", full_payment_cents)
    if available_w > contracted_w:
        raise InputError("bad_value", "available_w must not exceed contracted_w")
    if contracted_w == 0:
        return None
    return full_payment_cents * available_w // contracted_w


def performance_factor_bp(delivered_w: int, committed_w: int) -> int | None:
    """Delivered share of commitment in bp; may exceed 100% on overdelivery.

    Unknown when nothing was committed.
    """
    validation.require_non_negative("delivered_w", delivered_w)
    validation.require_non_negative("committed_w", committed_w)
    if committed_w == 0:
        return None
    return delivered_w * validation.FULL_BP // committed_w


def shortfall_penalty_cents(
    committed_w: int, delivered_w: int, penalty_rate_cents_per_kw: int
) -> int:
    """Penalty on undelivered commitment, rounded up to whole cents.

    Delivering at or above commitment incurs no penalty and no bonus here.
    """
    validation.require_non_negative("committed_w", committed_w)
    validation.require_non_negative("delivered_w", delivered_w)
    validation.require_non_negative("penalty_rate_cents_per_kw", penalty_rate_cents_per_kw)
    shortfall_w = max(committed_w - delivered_w, 0)
    return validation.ceil_div(shortfall_w * penalty_rate_cents_per_kw, 1_000)


def net_grid_services_revenue_cents(
    gross_revenue_cents: int, penalties_cents: int, fees_cents: int
) -> int:
    """Revenue after penalties and market fees; may be negative."""
    validation.require_non_negative("gross_revenue_cents", gross_revenue_cents)
    validation.require_non_negative("penalties_cents", penalties_cents)
    validation.require_non_negative("fees_cents", fees_cents)
    return gross_revenue_cents - penalties_cents - fees_cents


def response_energy_wh(response_w: int, duration_minutes: int) -> int:
    """Energy delivered by a response held for whole minutes, floored."""
    validation.require_non_negative("response_w", response_w)
    validation.require_non_negative("duration_minutes", duration_minutes)
    return response_w * duration_minutes // 60


def required_headroom_w(committed_response_w: int, reserve_margin_bp: int) -> int:
    """Capacity to hold for a commitment plus its reserve margin.

    Rounds up, so the stated headroom truly covers commitment and margin.
    """
    validation.require_non_negative("committed_response_w", committed_response_w)
    validation.require_bp("reserve_margin_bp", reserve_margin_bp)
    return validation.ceil_div(
        committed_response_w * (validation.FULL_BP + reserve_margin_bp), validation.FULL_BP
    )


def state_of_charge_needed_bp(committed_wh: int, usable_capacity_wh: int) -> int | None:
    """Share of usable storage a commitment occupies, in bp.

    Committing beyond usable capacity is refused; unknown with no storage.
    """
    return validation.ratio_bp(
        "committed_wh", committed_wh, "usable_capacity_wh", usable_capacity_wh
    )


def stacking_revenue_cents(
    frequency_response_cents: int, capacity_cents: int, ancillary_cents: int
) -> int:
    """Total revenue from stacking services on the same asset."""
    validation.require_non_negative("frequency_response_cents", frequency_response_cents)
    validation.require_non_negative("capacity_cents", capacity_cents)
    validation.require_non_negative("ancillary_cents", ancillary_cents)
    return frequency_response_cents + capacity_cents + ancillary_cents


def net_revenue_per_kw_cents(
    gross_revenue_cents: int, penalties_cents: int, committed_w: int
) -> int | None:
    """Net revenue per committed kilowatt; negative when penalties dominate.

    Unknown with no commitment; truncated toward zero either way.
    """
    validation.require_non_negative("gross_revenue_cents", gross_revenue_cents)
    validation.require_non_negative("penalties_cents", penalties_cents)
    validation.require_non_negative("committed_w", committed_w)
    if committed_w == 0:
        return None
    net_cents = gross_revenue_cents - penalties_cents
    if net_cents >= 0:
        return net_cents * 1_000 // committed_w
    return -((-net_cents) * 1_000 // committed_w)


def derating_adjusted_capacity_w(nameplate_w: int, derating_bp: int) -> int:
    """Capacity creditable after a derating factor, floored to watts."""
    validation.require_non_negative("nameplate_w", nameplate_w)
    validation.require_bp("derating_bp", derating_bp)
    return nameplate_w * (validation.FULL_BP - derating_bp) // validation.FULL_BP


def qualification_margin_w(available_w: int, minimum_w: int) -> int:
    """Capacity above a market minimum; negative means not yet qualified."""
    validation.require_non_negative("available_w", available_w)
    validation.require_non_negative("minimum_w", minimum_w)
    return available_w - minimum_w


def penalty_share_bp(penalties_cents: int, gross_revenue_cents: int) -> int | None:
    """Penalties as a share of gross revenue, in bp; may exceed 100%.

    Unknown when there was no gross revenue to measure against.
    """
    validation.require_non_negative("penalties_cents", penalties_cents)
    validation.require_non_negative("gross_revenue_cents", gross_revenue_cents)
    if gross_revenue_cents == 0:
        return None
    return penalties_cents * validation.FULL_BP // gross_revenue_cents


def droop_response_w(deviation_millihertz: int, droop_w_per_hz: int) -> int:
    """Signed response called for by a frequency deviation under droop.

    Positive deviation (frequency high) calls for absorbing power, negative
    for injecting; truncated toward zero so response is never overstated.
    Deviations beyond five hertz are outside the modelled band and refused.
    """
    validation.require_range("deviation_millihertz", deviation_millihertz, -5_000, 5_000)
    validation.require_non_negative("droop_w_per_hz", droop_w_per_hz)
    product = deviation_millihertz * droop_w_per_hz
    if product >= 0:
        return product // 1_000
    return -((-product) // 1_000)
