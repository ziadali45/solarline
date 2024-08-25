"""Leasing arithmetic for solar equipment and roofs, in integers.

Money is integer cents, rates are integer basis points where 10000
bp is 100 percent, and terms are whole months, days or years as
each model states. Present values are integer loops that floor at
each stated step rather than float discounting. A ratio without a
denominator returns None, differences that can favour either side
keep their sign, and out-of-band inputs are refused, not clamped.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "buyout_price_cents",
    "early_termination_fee_cents",
    "escalated_rent_cents",
    "insurance_pass_through_cents",
    "late_fee_cents",
    "lease_payment_split_cents",
    "lease_residual_value_cents",
    "lease_term_remaining_value_cents",
    "lease_vs_buy_difference_cents",
    "rent_abatement_cents",
    "roof_rent_per_panel_cents",
    "security_deposit_cover_months_x10",
]


def lease_payment_split_cents(payment_cents: int, principal_bp: int) -> tuple[int, int]:
    """Split one payment into principal and interest parts.

    Principal floors and interest takes the remainder, so the
    parts always sum back to the payment exactly."""
    validation.require_non_negative("payment_cents", payment_cents)
    validation.require_bp("principal_bp", principal_bp)
    principal_cents = payment_cents * principal_bp // 10000
    return principal_cents, payment_cents - principal_cents


def lease_residual_value_cents(cost_cents: int, term_years: int, useful_life_years: int) -> int:
    """Straight-line value left when the lease term ends.

    The residual is the share of useful life the term did not
    consume; a term beyond the life is refused."""
    validation.require_non_negative("cost_cents", cost_cents)
    validation.require_non_negative("term_years", term_years)
    validation.require_positive("useful_life_years", useful_life_years)
    if term_years > useful_life_years:
        raise errors.InputError("term_over_life", "term_years must not exceed useful_life_years")
    return cost_cents * (useful_life_years - term_years) // useful_life_years


def buyout_price_cents(residual_cents: int, buyout_premium_bp: int, arrears_cents: int) -> int:
    """Price to own the asset outright at term end.

    The premium over residual rounds up in the lessor's favour,
    and arrears must clear before title moves."""
    validation.require_non_negative("residual_cents", residual_cents)
    validation.require_bp("buyout_premium_bp", buyout_premium_bp)
    validation.require_non_negative("arrears_cents", arrears_cents)
    premium_cents = validation.ceil_div(residual_cents * buyout_premium_bp, 10000)
    return residual_cents + premium_cents + arrears_cents


def lease_vs_buy_difference_cents(
    monthly_lease_cents: int,
    months: int,
    buy_price_cents: int,
    monthly_discount_bp: int,
) -> int:
    """Present value of leasing less the outright purchase price.

    Payments discount month by month in a flooring integer
    loop; positive means leasing costs more today."""
    validation.require_non_negative("monthly_lease_cents", monthly_lease_cents)
    validation.require_positive("months", months)
    validation.require_non_negative("buy_price_cents", buy_price_cents)
    validation.require_bp("monthly_discount_bp", monthly_discount_bp)
    if months > 600:
        raise errors.InputError("months_over_600", "months must not exceed 600")
    present_value_cents = 0
    for month in range(1, months + 1):
        payment_cents = monthly_lease_cents
        for _ in range(month):
            payment_cents = payment_cents * 10000 // (10000 + monthly_discount_bp)
        present_value_cents += payment_cents
    return present_value_cents - buy_price_cents


def escalated_rent_cents(base_monthly_cents: int, escalation_bp: int, year: int) -> int:
    """Monthly rent in a stated lease year, floored yearly.

    Year one pays base rent; each anniversary compounds the
    escalation share on the previous floored rent."""
    validation.require_non_negative("base_monthly_cents", base_monthly_cents)
    validation.require_bp("escalation_bp", escalation_bp)
    validation.require_positive("year", year)
    if year > 50:
        raise errors.InputError("year_over_50", "year must not exceed 50")
    rent_cents = base_monthly_cents
    for _ in range(year - 1):
        rent_cents = rent_cents * (10000 + escalation_bp) // 10000
    return rent_cents


def security_deposit_cover_months_x10(deposit_cents: int, monthly_rent_cents: int) -> int | None:
    """Months of rent the deposit covers, in tenths of a month.

    Tenths separate a six-week deposit from two full months
    without floats; rent-free terms return None."""
    validation.require_non_negative("deposit_cents", deposit_cents)
    validation.require_non_negative("monthly_rent_cents", monthly_rent_cents)
    if monthly_rent_cents == 0:
        return None
    return deposit_cents * 10 // monthly_rent_cents


def late_fee_cents(
    overdue_cents: int,
    late_bp_per_month: int,
    months_overdue: int,
    cap_cents: int,
) -> int:
    """Late fee on overdue rent, simple per month and capped.

    It accrues without compounding on itself and stops at the
    contractual cap that keeps it a fee, not a penalty."""
    validation.require_non_negative("overdue_cents", overdue_cents)
    validation.require_bp("late_bp_per_month", late_bp_per_month)
    validation.require_non_negative("months_overdue", months_overdue)
    validation.require_non_negative("cap_cents", cap_cents)
    accrued_cents = overdue_cents * late_bp_per_month * months_overdue // 10000
    return min(accrued_cents, cap_cents)


def insurance_pass_through_cents(
    annual_premium_cents: int, tenant_share_bp: int, months: int
) -> int:
    """Tenant's share of the premium for part of a year.

    The annual share floors first, then occupied months
    prorate it over twelve."""
    validation.require_non_negative("annual_premium_cents", annual_premium_cents)
    validation.require_bp("tenant_share_bp", tenant_share_bp)
    validation.require_range("months", months, 0, 12)
    share_cents = annual_premium_cents * tenant_share_bp // 10000
    return share_cents * months // 12


def roof_rent_per_panel_cents(annual_roof_rent_cents: int, panel_count: int) -> int | None:
    """Annual roof rent carried by each panel, rounded up.

    Per-panel charges then recover at least the roof rent;
    no panels means no allocation, hence None."""
    validation.require_non_negative("annual_roof_rent_cents", annual_roof_rent_cents)
    validation.require_non_negative("panel_count", panel_count)
    if panel_count == 0:
        return None
    return validation.ceil_div(annual_roof_rent_cents, panel_count)


def lease_term_remaining_value_cents(
    monthly_rent_cents: int, remaining_months: int, annual_discount_bp: int
) -> int:
    """Present value of rent still to run, discounted yearly.

    The first year is face value; each later twelve-month
    block discounts one more year through the loop."""
    validation.require_non_negative("monthly_rent_cents", monthly_rent_cents)
    validation.require_non_negative("remaining_months", remaining_months)
    validation.require_bp("annual_discount_bp", annual_discount_bp)
    if remaining_months > 600:
        raise errors.InputError("remaining_months_over_600", "remaining_months must not exceed 600")
    total_cents = 0
    block_rent_cents = monthly_rent_cents
    for month in range(remaining_months):
        if month and month % 12 == 0:
            block_rent_cents = block_rent_cents * 10000 // (10000 + annual_discount_bp)
        total_cents += block_rent_cents
    return total_cents


def early_termination_fee_cents(
    monthly_rent_cents: int,
    remaining_months: int,
    fee_bp: int,
    reletting_saving_cents: int,
) -> int:
    """Fee for ending early: share of remaining rent, less saving.

    A good reletting can make the result negative, a credit
    owed back; that sign is kept, not floored."""
    validation.require_non_negative("monthly_rent_cents", monthly_rent_cents)
    validation.require_non_negative("remaining_months", remaining_months)
    validation.require_bp("fee_bp", fee_bp)
    validation.require_non_negative("reletting_saving_cents", reletting_saving_cents)
    gross_fee_cents = monthly_rent_cents * remaining_months * fee_bp // 10000
    return gross_fee_cents - reletting_saving_cents


def rent_abatement_cents(
    monthly_rent_cents: int,
    abatement_days: int,
    days_in_month: int,
    abatement_bp: int,
) -> int:
    """Rent forgiven while the roof or plant is unusable.

    The abated share floors, then unusable days prorate over
    the actual month length; excess days are refused."""
    validation.require_non_negative("monthly_rent_cents", monthly_rent_cents)
    validation.require_non_negative("abatement_days", abatement_days)
    validation.require_range("days_in_month", days_in_month, 28, 31)
    validation.require_bp("abatement_bp", abatement_bp)
    if abatement_days > days_in_month:
        raise errors.InputError(
            "abatement_over_month",
            "abatement_days must not exceed days_in_month",
        )
    abated_cents = monthly_rent_cents * abatement_bp // 10000
    return abated_cents * abatement_days // days_in_month
