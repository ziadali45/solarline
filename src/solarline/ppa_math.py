"""Power purchase agreement arithmetic in exact integer cents.

Money is integer cents, rates are integer basis points where 10000
bp is 100 percent, energy is watt-hours and prices are cents per
kilowatt-hour. Escalation and discounting run as integer loops
that floor once per year. Ratios with an absent denominator return
None, settlements that can favour either party keep their sign,
and inputs outside a model's band are refused, never clamped.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "availability_guarantee_settlement_cents",
    "credit_support_cents",
    "deemed_energy_payment_cents",
    "escalated_price_cents_per_kwh",
    "floor_collar_settlement_cents",
    "indexation_adjusted_cents",
    "merchant_tail_value_cents",
    "offtaker_concentration_bp",
    "ppa_coverage_ratio_bp",
    "ppa_revenue_cents",
    "shortfall_ld_cents",
    "termination_amount_cents",
]


def ppa_revenue_cents(delivered_wh: int, price_cents_per_kwh: int) -> int:
    """Revenue for metered delivery at the contract price, floored.

    Curtailed or deemed energy settles under its own clause, not here."""
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    return delivered_wh * price_cents_per_kwh // 1000


def escalated_price_cents_per_kwh(
    base_price_cents_per_kwh: int, escalation_bp: int, year: int
) -> int:
    """Contract price in a stated year, floored once per year.

    Year one is the base price; each later year compounds the
    escalation share on the previous floored price."""
    validation.require_non_negative("base_price_cents_per_kwh", base_price_cents_per_kwh)
    validation.require_bp("escalation_bp", escalation_bp)
    validation.require_positive("year", year)
    if year > 50:
        raise InputError("year_over_50", "year must not exceed 50")
    price = base_price_cents_per_kwh
    for _ in range(year - 1):
        price = price * (10000 + escalation_bp) // 10000
    return price


def shortfall_ld_cents(
    contracted_wh: int,
    delivered_wh: int,
    ld_rate_cents_per_kwh: int,
    cap_cents: int,
) -> int:
    """Liquidated damages for delivering less than contracted.

    Only the shortfall is priced, and damages stop at the
    negotiated cap; meeting the volume owes nothing."""
    validation.require_non_negative("contracted_wh", contracted_wh)
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_non_negative("ld_rate_cents_per_kwh", ld_rate_cents_per_kwh)
    validation.require_non_negative("cap_cents", cap_cents)
    if delivered_wh >= contracted_wh:
        return 0
    damages = (contracted_wh - delivered_wh) * ld_rate_cents_per_kwh // 1000
    return min(damages, cap_cents)


def availability_guarantee_settlement_cents(
    guaranteed_bp: int,
    actual_bp: int,
    annual_fee_cents: int,
    penalty_multiple_bp: int,
) -> int:
    """Fee rebate owed when availability misses its guarantee.

    The bp shortfall scaled by the penalty multiple (10000 bp
    is one-for-one) sets the share of annual fee rebated."""
    validation.require_bp("guaranteed_bp", guaranteed_bp)
    validation.require_bp("actual_bp", actual_bp)
    validation.require_non_negative("annual_fee_cents", annual_fee_cents)
    validation.require_bp("penalty_multiple_bp", penalty_multiple_bp, maximum=50000)
    if actual_bp >= guaranteed_bp:
        return 0
    shortfall_bp = guaranteed_bp - actual_bp
    return annual_fee_cents * shortfall_bp * penalty_multiple_bp // 100_000_000


def merchant_tail_value_cents(
    annual_wh: int,
    merchant_price_cents_per_kwh: int,
    tail_years: int,
    discount_bp: int,
) -> int:
    """Present value of merchant sales after the contract ends.

    Each tail year earns the same energy, discounted one more
    year than the last through a flooring integer loop."""
    validation.require_non_negative("annual_wh", annual_wh)
    validation.require_non_negative("merchant_price_cents_per_kwh", merchant_price_cents_per_kwh)
    validation.require_non_negative("tail_years", tail_years)
    validation.require_bp("discount_bp", discount_bp)
    if tail_years > 50:
        raise InputError("tail_years_over_50", "tail_years must not exceed 50")
    yearly_cents = annual_wh * merchant_price_cents_per_kwh // 1000
    total_cents = 0
    discounted_cents = yearly_cents
    for _ in range(tail_years):
        discounted_cents = discounted_cents * 10000 // (10000 + discount_bp)
        total_cents += discounted_cents
    return total_cents


def ppa_coverage_ratio_bp(contracted_wh: int, expected_generation_wh: int) -> int | None:
    """Contracted volume as bp of expected generation.

    Above 10000 bp the plant has over-contracted and must buy
    the difference in; no expected generation returns None."""
    validation.require_non_negative("contracted_wh", contracted_wh)
    validation.require_non_negative("expected_generation_wh", expected_generation_wh)
    if expected_generation_wh == 0:
        return None
    return contracted_wh * 10000 // expected_generation_wh


def floor_collar_settlement_cents(
    delivered_wh: int,
    market_price_cents_per_kwh: int,
    floor_price_cents_per_kwh: int,
    collar_price_cents_per_kwh: int,
) -> int:
    """Top-up or clawback holding the realised price in a band.

    Below the floor the offtaker tops up, above the collar the
    generator hands excess back, so settlement is signed."""
    validation.require_non_negative("delivered_wh", delivered_wh)
    validation.require_range(
        "market_price_cents_per_kwh", market_price_cents_per_kwh, -100000, 100000
    )
    validation.require_non_negative("floor_price_cents_per_kwh", floor_price_cents_per_kwh)
    validation.require_non_negative("collar_price_cents_per_kwh", collar_price_cents_per_kwh)
    if floor_price_cents_per_kwh > collar_price_cents_per_kwh:
        raise InputError("floor_over_collar", "floor price must not exceed collar price")
    effective = min(
        max(market_price_cents_per_kwh, floor_price_cents_per_kwh),
        collar_price_cents_per_kwh,
    )
    return delivered_wh * (effective - market_price_cents_per_kwh) // 1000


def indexation_adjusted_cents(
    base_cents: int, base_index_points: int, current_index_points: int
) -> int | None:
    """Amount restated by an index movement since the base date.

    The base scales by current over base index points and
    floors; a missing base index returns None."""
    validation.require_non_negative("base_cents", base_cents)
    validation.require_non_negative("base_index_points", base_index_points)
    validation.require_positive("current_index_points", current_index_points)
    if base_index_points == 0:
        return None
    return base_cents * current_index_points // base_index_points


def deemed_energy_payment_cents(deemed_wh: int, price_cents_per_kwh: int, deemed_bp: int) -> int:
    """Payment for energy the plant would have delivered if able.

    The deemed share applies to energy first, then recognised
    kilowatt-hours are priced; both steps floor."""
    validation.require_non_negative("deemed_wh", deemed_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    validation.require_bp("deemed_bp", deemed_bp)
    recognised_wh = deemed_wh * deemed_bp // 10000
    return recognised_wh * price_cents_per_kwh // 1000


def termination_amount_cents(
    remaining_years: int,
    annual_revenue_cents: int,
    termination_bp: int,
    outstanding_debt_cents: int,
) -> int:
    """Early-termination payment: debt whole plus lost margin.

    Debt is repaid in full; equity gets the agreed share of
    revenue over the years that will now never run."""
    validation.require_non_negative("remaining_years", remaining_years)
    validation.require_non_negative("annual_revenue_cents", annual_revenue_cents)
    validation.require_bp("termination_bp", termination_bp)
    validation.require_non_negative("outstanding_debt_cents", outstanding_debt_cents)
    if remaining_years > 50:
        raise InputError("remaining_years_over_50", "remaining_years must not exceed 50")
    lost_margin = annual_revenue_cents * remaining_years * termination_bp // 10000
    return outstanding_debt_cents + lost_margin


def credit_support_cents(monthly_revenue_cents: int, cover_months: int, support_bp: int) -> int:
    """Letter-of-credit size covering months of contract revenue.

    The share of revenue at risk rounds up, because a line a
    cent short of agreed cover is not that cover."""
    validation.require_non_negative("monthly_revenue_cents", monthly_revenue_cents)
    validation.require_positive("cover_months", cover_months)
    validation.require_bp("support_bp", support_bp)
    at_risk_cents = monthly_revenue_cents * cover_months
    return validation.ceil_div(at_risk_cents * support_bp, 10000)


def offtaker_concentration_bp(offtaker_wh: int, total_contracted_wh: int) -> int | None:
    """One buyer's share of everything contracted, in bp.

    An offtaker cannot hold more than the total book, and an
    empty book returns None rather than zero."""
    return validation.ratio_bp(
        "offtaker_wh", offtaker_wh, "total_contracted_wh", total_contracted_wh
    )
