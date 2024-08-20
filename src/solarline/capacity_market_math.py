"""Capacity-market arithmetic: de-rating, obligations, penalties.

Capacity is integer watts, money is integer cents, prices are cents
per kilowatt (per year where stated) and factors or shares are basis
points (bp, 10_000 bp is 100%).  Division truncates toward zero,
signed balances included.  Coverage of an obligation may honestly
exceed 100% and is reported as such, while a rate with no obligation
or no revenue behind it returns ``None`` rather than a fabricated
zero.  Elapsed time beyond the obligation window is a contradiction
and is refused, never clamped to fit.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "availability_deduction_cents",
    "availability_rate_bp",
    "capacity_needed_for_obligation_w",
    "capacity_payment_for_period_cents",
    "contracted_capacity_w",
    "market_derated_capacity_w",
    "net_capacity_revenue_cents",
    "obligation_balance_w",
    "obligation_coverage_bp",
    "penalty_exposure_cents",
    "penalty_share_of_revenue_bp",
    "remaining_obligation_hours",
    "revenue_per_derated_kw_cents",
    "stress_event_delivery_bp",
]


def market_derated_capacity_w(nameplate_w: int, derating_bp: int) -> int:
    """Capacity the market credits after de-rating the nameplate."""
    validation.require_non_negative("nameplate_w", nameplate_w)
    validation.require_bp("derating_bp", derating_bp)
    return nameplate_w * derating_bp // validation.FULL_BP


def contracted_capacity_w(derated_w: int, share_bp: int) -> int:
    """Share of de-rated capacity actually sold into the auction."""
    validation.require_non_negative("derated_w", derated_w)
    validation.require_bp("share_bp", share_bp)
    return derated_w * share_bp // validation.FULL_BP


def capacity_needed_for_obligation_w(obligation_w: int, derating_bp: int) -> int:
    """Nameplate to hold so de-rating still leaves the obligation met."""
    validation.require_non_negative("obligation_w", obligation_w)
    validation.require_range("derating_bp", derating_bp, 1, validation.FULL_BP)
    return validation.ceil_div(obligation_w * validation.FULL_BP, derating_bp)


def obligation_balance_w(available_w: int, obligation_w: int) -> int:
    """Signed headroom against the obligation; negative is a shortfall."""
    validation.require_non_negative("available_w", available_w)
    validation.require_non_negative("obligation_w", obligation_w)
    return available_w - obligation_w


def obligation_coverage_bp(available_w: int, obligation_w: int) -> int | None:
    """Available capacity as a share of the obligation, over 100% allowed."""
    validation.require_non_negative("available_w", available_w)
    validation.require_non_negative("obligation_w", obligation_w)
    if obligation_w == 0:
        return None
    return available_w * validation.FULL_BP // obligation_w


def stress_event_delivery_bp(delivered_w: int, obligation_w: int) -> int | None:
    """Share of the obligation delivered when the stress event called."""
    return validation.ratio_bp("delivered_w", delivered_w, "obligation_w", obligation_w)


def availability_rate_bp(available_hours: int, obligation_hours: int) -> int | None:
    """Share of obligated hours the unit declared itself available."""
    return validation.ratio_bp(
        "available_hours", available_hours, "obligation_hours", obligation_hours
    )


def remaining_obligation_hours(total_hours: int, elapsed_hours: int) -> int:
    """Obligation window still to run; elapsed beyond it is refused."""
    validation.require_non_negative("total_hours", total_hours)
    validation.require_non_negative("elapsed_hours", elapsed_hours)
    if elapsed_hours > total_hours:
        raise InputError("bad_value", "elapsed_hours must not exceed total_hours")
    return total_hours - elapsed_hours


def capacity_payment_for_period_cents(contracted_w: int, price_cents: int, days: int) -> int:
    """Pro-rated capacity payment for part of a delivery year."""
    validation.require_non_negative("contracted_w", contracted_w)
    validation.require_non_negative("price_cents", price_cents)
    validation.require_range("days", days, 0, 366)
    return contracted_w * price_cents * days // (1_000 * 365)


def availability_deduction_cents(
    payment_cents: int, availability_bp: int, threshold_bp: int
) -> int:
    """Payment clawed back when availability falls under the threshold."""
    validation.require_non_negative("payment_cents", payment_cents)
    validation.require_bp("availability_bp", availability_bp)
    validation.require_bp("threshold_bp", threshold_bp)
    if availability_bp >= threshold_bp:
        return 0
    return payment_cents * (threshold_bp - availability_bp) // validation.FULL_BP


def penalty_exposure_cents(
    shortfall_w: int,
    penalty_cents_per_kw: int,
    cap_bp: int,
    revenue_cents: int,
) -> int:
    """Worst-case penalty for a shortfall, capped as the contract caps it."""
    validation.require_non_negative("shortfall_w", shortfall_w)
    validation.require_non_negative("penalty_cents_per_kw", penalty_cents_per_kw)
    validation.require_bp("cap_bp", cap_bp)
    validation.require_non_negative("revenue_cents", revenue_cents)
    raw = shortfall_w * penalty_cents_per_kw // 1_000
    cap = revenue_cents * cap_bp // validation.FULL_BP
    return min(raw, cap)


def penalty_share_of_revenue_bp(penalty_cents: int, revenue_cents: int) -> int | None:
    """Penalty as a share of revenue; over 100% is reported, not hidden."""
    validation.require_non_negative("penalty_cents", penalty_cents)
    validation.require_non_negative("revenue_cents", revenue_cents)
    if revenue_cents == 0:
        return None
    return penalty_cents * validation.FULL_BP // revenue_cents


def net_capacity_revenue_cents(gross_cents: int, penalty_cents: int, testing_cents: int) -> int:
    """Signed capacity income after penalties and proving tests."""
    validation.require_non_negative("gross_cents", gross_cents)
    validation.require_non_negative("penalty_cents", penalty_cents)
    validation.require_non_negative("testing_cents", testing_cents)
    return gross_cents - penalty_cents - testing_cents


def revenue_per_derated_kw_cents(revenue_cents: int, derated_w: int) -> int | None:
    """Revenue earned per de-rated kilowatt; unknown with no capacity."""
    validation.require_non_negative("revenue_cents", revenue_cents)
    validation.require_non_negative("derated_w", derated_w)
    if derated_w == 0:
        return None
    return revenue_cents * 1_000 // derated_w
