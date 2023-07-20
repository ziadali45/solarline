"""Investment arithmetic for solar projects in exact integer cents.

Money is integer cents, rates are integer basis points where 10000
bp is the whole, and energy is whole kilowatt-hours. Discounting and
escalation run as integer loops that floor once per year, so results
are reproducible to the cent. A ratio whose denominator is absent
returns None rather than a fabricated number, and no input is ever
silently clamped into range.
"""

from __future__ import annotations

from solarline.errors import InputError
from solarline.validation import require_non_negative, require_positive


def _require_bp(field: str, value: int) -> int:
    """A rate stated in basis points must not exceed the whole."""
    require_non_negative(field, value)
    if value > 10000:
        raise InputError(f"bp_over_10000_{field}", f"{field} must not exceed 10000 bp")
    return value


def _require_years(field: str, value: int) -> int:
    """A project horizon is a positive span of at most fifty years."""
    require_positive(field, value)
    if value > 50:
        raise InputError(f"{field}_over_50", f"{field} must not exceed 50")
    return value


def npv_cents(initial_cents: int, cashflows_cents: tuple[int, ...], discount_bp: int) -> int:
    """Net present value of yearly cashflows less the initial outlay.

    Each cashflow is discounted one year at a time with integer
    division, so year three is floored three times on its way back.
    Cashflows may be negative; the outlay and rate may not.
    """
    require_non_negative("initial_cents", initial_cents)
    if not cashflows_cents:
        raise InputError("empty_cashflows", "cashflows_cents must not be empty")
    if len(cashflows_cents) > 50:
        raise InputError("cashflows_over_50", "cashflows_cents must hold at most 50 years")
    _require_bp("discount_bp", discount_bp)
    total_cents = -initial_cents
    for year, cashflow_cents in enumerate(cashflows_cents, start=1):
        discounted_cents = cashflow_cents
        for _ in range(year):
            discounted_cents = discounted_cents * 10000 // (10000 + discount_bp)
        total_cents += discounted_cents
    return total_cents


def irr_approx_bp(initial_cents: int, annual_cashflow_cents: int, years: int) -> int | None:
    """Internal rate of return by integer bisection over basis points.

    The bracket runs from zero to 10000 bp. None is returned when the
    project never repays even undiscounted, or when it still profits
    at a 100 percent discount rate, because the root lies outside.
    """
    require_positive("initial_cents", initial_cents)
    _require_years("years", years)
    cashflows = (annual_cashflow_cents,) * years
    if npv_cents(initial_cents, cashflows, 0) <= 0:
        return None
    if npv_cents(initial_cents, cashflows, 10000) > 0:
        return None
    low_bp, high_bp = 0, 10000
    while high_bp - low_bp > 1:
        mid_bp = (low_bp + high_bp) // 2
        if npv_cents(initial_cents, cashflows, mid_bp) > 0:
            low_bp = mid_bp
        else:
            high_bp = mid_bp
    return low_bp


def lcoe_cents_per_kwh(total_cost_cents: int, lifetime_kwh: int) -> int | None:
    """Levelised cost per kilowatt-hour over the project lifetime.

    The division rounds up so the tariff that recovers cost is never
    understated by a fraction of a cent. Zero lifetime energy has no
    denominator and returns None.
    """
    require_non_negative("total_cost_cents", total_cost_cents)
    require_non_negative("lifetime_kwh", lifetime_kwh)
    if lifetime_kwh == 0:
        return None
    return -(-total_cost_cents // lifetime_kwh)


def debt_service_coverage_bp(cash_available_cents: int, debt_service_cents: int) -> int | None:
    """Cash available for debt service as basis points of that service.

    A coverage of 10000 bp exactly meets the payment; below that the
    project falls short. No debt service means no ratio, hence None.
    Cash available may be negative in a bad year and keeps its sign.
    """
    require_non_negative("debt_service_cents", debt_service_cents)
    if debt_service_cents == 0:
        return None
    return cash_available_cents * 10000 // debt_service_cents


def equity_payback_years_x10(equity_cents: int, annual_cashflow_cents: int) -> int | None:
    """Simple payback of the equity stake in tenths of a year, rounded up.

    A non-positive annual cashflow never pays the stake back, so the
    result is None rather than an infinite or negative horizon.
    """
    require_non_negative("equity_cents", equity_cents)
    if annual_cashflow_cents <= 0:
        return None
    return -(-equity_cents * 10 // annual_cashflow_cents)


def tax_credit_value_cents(eligible_cents: int, credit_bp: int) -> int:
    """Value of a percentage tax credit on the eligible spend, floored.

    The credit rate is basis points of eligible cost; flooring keeps
    the claimed credit from exceeding the statutory share by a cent.
    """
    require_non_negative("eligible_cents", eligible_cents)
    _require_bp("credit_bp", credit_bp)
    return eligible_cents * credit_bp // 10000


def depreciation_year_value_cents(
    cost_cents: int, salvage_cents: int, life_years: int, year: int
) -> int:
    """Straight-line depreciation charge for one stated year.

    The depreciable base spreads evenly with floor division and the
    final year absorbs the remainder, so the charges sum exactly to
    cost less salvage over the life.
    """
    require_non_negative("cost_cents", cost_cents)
    require_non_negative("salvage_cents", salvage_cents)
    _require_years("life_years", life_years)
    require_positive("year", year)
    if salvage_cents > cost_cents:
        raise InputError("salvage_over_cost", "salvage_cents must not exceed cost_cents")
    if year > life_years:
        raise InputError("year_over_life", "year must not exceed life_years")
    base_cents = cost_cents - salvage_cents
    annual_cents = base_cents // life_years
    if year < life_years:
        return annual_cents
    return base_cents - annual_cents * (life_years - 1)


def residual_value_cents(cost_cents: int, decline_bp: int, years: int) -> int:
    """Remaining value after yearly percentage decline, floored each year.

    Compounding is an integer loop: each year keeps the stated share
    of the previous year's value, so the path is exact to the cent.
    """
    require_non_negative("cost_cents", cost_cents)
    _require_bp("decline_bp", decline_bp)
    require_non_negative("years", years)
    if years > 50:
        raise InputError("years_over_50", "years must not exceed 50")
    value_cents = cost_cents
    for _ in range(years):
        value_cents = value_cents * (10000 - decline_bp) // 10000
    return value_cents


def insurance_premium_cents(capex_cents: int, premium_bp: int) -> int:
    """Annual insurance premium as basis points of capital cost, rounded up.

    Premiums round up to the cent in the insurer's favour, unlike the
    tax credit which floors; the asymmetry is stated, not accidental.
    """
    require_non_negative("capex_cents", capex_cents)
    _require_bp("premium_bp", premium_bp)
    return -(-capex_cents * premium_bp // 10000)


def om_escalation_cents(base_cents: int, escalation_bp: int, years: int) -> int:
    """Operations cost after yearly escalation, floored once per year.

    Year zero returns the base cost unchanged; each later year grows
    by the escalation rate in basis points through the integer loop.
    """
    require_non_negative("base_cents", base_cents)
    _require_bp("escalation_bp", escalation_bp)
    require_non_negative("years", years)
    if years > 50:
        raise InputError("years_over_50", "years must not exceed 50")
    value_cents = base_cents
    for _ in range(years):
        value_cents = value_cents * (10000 + escalation_bp) // 10000
    return value_cents


def refinancing_saving_cents(
    old_payment_cents: int,
    new_payment_cents: int,
    remaining_months: int,
    fees_cents: int,
) -> int:
    """Net saving from refinancing over the remaining term, signed.

    Monthly saving times remaining months less the fees; a negative
    result means the new loan costs more overall and is kept visible.
    """
    require_non_negative("old_payment_cents", old_payment_cents)
    require_non_negative("new_payment_cents", new_payment_cents)
    require_positive("remaining_months", remaining_months)
    require_non_negative("fees_cents", fees_cents)
    return (old_payment_cents - new_payment_cents) * remaining_months - fees_cents


def break_even_tariff_cents_per_kwh(annual_cost_cents: int, annual_kwh: int) -> int | None:
    """Tariff per kilowatt-hour that exactly covers annual cost, rounded up.

    Zero annual generation has no denominator and returns None; the
    ceiling division keeps the break-even tariff from falling a
    fraction of a cent short of covering the stated cost.
    """
    require_non_negative("annual_cost_cents", annual_cost_cents)
    require_non_negative("annual_kwh", annual_kwh)
    if annual_kwh == 0:
        return None
    return -(-annual_cost_cents // annual_kwh)
