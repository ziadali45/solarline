"""Solar lease and subscription payment arithmetic.

Money is integer cents, subscribed capacity is watts (W), energy is watt-hours
(Wh) and rates are integer basis points (bp, where ``FULL_BP`` is 100%). All
arithmetic is exact integer arithmetic; where a division cannot be exact the
rounding direction is stated in the function docstring, and payments floor so a
subscriber is never billed a fraction of a cent that was not contracted. A
ratio whose denominator is absent returns ``None`` -- unknown -- rather than a
fabricated zero. Savings and shortfalls stay signed: paying more than the bill
avoided, or generating above the guarantee, is a real outcome, not an error to
clamp away. Escalators compound once per contract year, flooring each year,
so a quoted year payment is reproducible from the year before it.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "annual_subscription_cents",
    "deposit_cover_bp",
    "early_termination_charge_cents",
    "effective_rate_cents_per_kwh",
    "escalated_monthly_payment_cents",
    "monthly_subscription_cents",
    "prepaid_discount_cents",
    "production_guarantee_credit_cents",
    "production_shortfall_bp",
    "remaining_payments_cents",
    "subscription_buyout_price_cents",
    "subscription_saving_cents",
    "subscription_saving_share_bp",
    "total_contract_payments_cents",
    "transfer_fee_cents",
]

_MAX_TERM_YEARS = 40


def _signed_share_bp(difference: int, denominator: int) -> int:
    """Signed share in bp, truncated toward zero so sign is never inflated."""
    if difference >= 0:
        return difference * validation.FULL_BP // denominator
    return -((-difference) * validation.FULL_BP // denominator)


def monthly_subscription_cents(capacity_w: int, rate_cents_per_kw_month: int) -> int:
    """Monthly payment for subscribed capacity, priced per kilowatt.

    Floors to whole cents: a part cent of contracted capacity is not billed.
    """
    validation.require_non_negative("capacity_w", capacity_w)
    validation.require_non_negative("rate_cents_per_kw_month", rate_cents_per_kw_month)
    return capacity_w * rate_cents_per_kw_month // 1_000


def annual_subscription_cents(monthly_cents: int, months_billed: int) -> int:
    """Payments over the billed months of one contract year."""
    validation.require_non_negative("monthly_cents", monthly_cents)
    validation.require_range("months_billed", months_billed, 1, 12)
    return monthly_cents * months_billed


def escalated_monthly_payment_cents(base_monthly_cents: int, escalator_bp: int, year: int) -> int:
    """Monthly payment in a contract year under a compounding escalator.

    Year 1 is the base payment; each later year applies the escalator once,
    flooring, so the schedule never drifts from annual repricing.
    """
    validation.require_non_negative("base_monthly_cents", base_monthly_cents)
    validation.require_bp("escalator_bp", escalator_bp)
    validation.require_range("year", year, 1, _MAX_TERM_YEARS)
    payment = base_monthly_cents
    for _ in range(year - 1):
        payment = payment * (validation.FULL_BP + escalator_bp) // validation.FULL_BP
    return payment


def total_contract_payments_cents(
    base_monthly_cents: int, escalator_bp: int, term_years: int
) -> int:
    """Every monthly payment across the full term, escalator included."""
    validation.require_non_negative("base_monthly_cents", base_monthly_cents)
    validation.require_bp("escalator_bp", escalator_bp)
    validation.require_range("term_years", term_years, 1, _MAX_TERM_YEARS)
    return sum(
        12 * escalated_monthly_payment_cents(base_monthly_cents, escalator_bp, year)
        for year in range(1, term_years + 1)
    )


def remaining_payments_cents(
    base_monthly_cents: int, escalator_bp: int, term_years: int, elapsed_years: int
) -> int:
    """Payments still owed after whole elapsed years; zero at term end."""
    validation.require_non_negative("base_monthly_cents", base_monthly_cents)
    validation.require_bp("escalator_bp", escalator_bp)
    validation.require_range("term_years", term_years, 1, _MAX_TERM_YEARS)
    validation.require_non_negative("elapsed_years", elapsed_years)
    if elapsed_years > term_years:
        raise InputError("bad_value", "elapsed_years must not exceed term_years")
    return sum(
        12 * escalated_monthly_payment_cents(base_monthly_cents, escalator_bp, year)
        for year in range(elapsed_years + 1, term_years + 1)
    )


def subscription_buyout_price_cents(
    fair_market_value_cents: int, buyout_discount_bp: int, arrears_cents: int
) -> int:
    """Price to own the system outright: discounted value plus arrears.

    The discount floors, so the buyer never pays a fraction of a cent above
    the discounted fair market value; arrears are owed in full.
    """
    validation.require_non_negative("fair_market_value_cents", fair_market_value_cents)
    validation.require_bp("buyout_discount_bp", buyout_discount_bp)
    validation.require_non_negative("arrears_cents", arrears_cents)
    discounted = (
        fair_market_value_cents * (validation.FULL_BP - buyout_discount_bp) // validation.FULL_BP
    )
    return discounted + arrears_cents


def early_termination_charge_cents(
    remaining_payments_value_cents: int, termination_share_bp: int
) -> int:
    """Contracted share of remaining payments owed on early exit, floored."""
    validation.require_non_negative(
        "remaining_payments_value_cents", remaining_payments_value_cents
    )
    validation.require_bp("termination_share_bp", termination_share_bp)
    return remaining_payments_value_cents * termination_share_bp // validation.FULL_BP


def production_guarantee_credit_cents(
    guaranteed_wh: int, actual_wh: int, credit_rate_cents_per_kwh: int
) -> int:
    """Credit for generation below the guarantee, priced per kilowatt-hour.

    Meeting or beating the guarantee earns no credit and no debit; only the
    shortfall is priced, flooring to whole cents.
    """
    validation.require_non_negative("guaranteed_wh", guaranteed_wh)
    validation.require_non_negative("actual_wh", actual_wh)
    validation.require_non_negative("credit_rate_cents_per_kwh", credit_rate_cents_per_kwh)
    if actual_wh >= guaranteed_wh:
        return 0
    return (guaranteed_wh - actual_wh) * credit_rate_cents_per_kwh // 1_000


def production_shortfall_bp(guaranteed_wh: int, actual_wh: int) -> int | None:
    """Shortfall against the guarantee in bp; negative when it is beaten.

    Unknown when nothing was guaranteed, since no share can be stated.
    """
    validation.require_non_negative("guaranteed_wh", guaranteed_wh)
    validation.require_non_negative("actual_wh", actual_wh)
    if guaranteed_wh == 0:
        return None
    return _signed_share_bp(guaranteed_wh - actual_wh, guaranteed_wh)


def effective_rate_cents_per_kwh(
    monthly_payment_cents: int, monthly_generation_wh: int
) -> int | None:
    """What subscribed energy effectively costs per kilowatt-hour.

    Unknown in a month with no generation; floors otherwise.
    """
    validation.require_non_negative("monthly_payment_cents", monthly_payment_cents)
    validation.require_non_negative("monthly_generation_wh", monthly_generation_wh)
    if monthly_generation_wh == 0:
        return None
    return monthly_payment_cents * 1_000 // monthly_generation_wh


def subscription_saving_cents(avoided_bill_cents: int, payment_cents: int) -> int:
    """Bill avoided minus subscription paid; negative means it cost more."""
    validation.require_non_negative("avoided_bill_cents", avoided_bill_cents)
    validation.require_non_negative("payment_cents", payment_cents)
    return avoided_bill_cents - payment_cents


def subscription_saving_share_bp(avoided_bill_cents: int, payment_cents: int) -> int | None:
    """Saving as a signed share of the bill avoided, in bp.

    Unknown when no bill was avoided; truncated toward zero either way.
    """
    validation.require_non_negative("avoided_bill_cents", avoided_bill_cents)
    validation.require_non_negative("payment_cents", payment_cents)
    if avoided_bill_cents == 0:
        return None
    return _signed_share_bp(avoided_bill_cents - payment_cents, avoided_bill_cents)


def prepaid_discount_cents(prepaid_cents: int, discount_bp: int) -> int:
    """Discount earned by prepaying, floored to whole cents."""
    validation.require_non_negative("prepaid_cents", prepaid_cents)
    validation.require_bp("discount_bp", discount_bp)
    return prepaid_cents * discount_bp // validation.FULL_BP


def transfer_fee_cents(
    remaining_contract_value_cents: int, transfer_fee_bp: int, cap_cents: int
) -> int:
    """Fee to transfer the subscription, at the contracted cap if lower.

    The cap is a term of the contract, applied after the share is floored.
    """
    validation.require_non_negative(
        "remaining_contract_value_cents", remaining_contract_value_cents
    )
    validation.require_bp("transfer_fee_bp", transfer_fee_bp)
    validation.require_non_negative("cap_cents", cap_cents)
    fee = remaining_contract_value_cents * transfer_fee_bp // validation.FULL_BP
    return min(fee, cap_cents)


def deposit_cover_bp(deposit_cents: int, monthly_payment_cents: int) -> int | None:
    """Deposit as a share of one monthly payment, in bp; may exceed 100%.

    Unknown when the monthly payment is zero, since cover cannot be stated.
    """
    validation.require_non_negative("deposit_cents", deposit_cents)
    validation.require_non_negative("monthly_payment_cents", monthly_payment_cents)
    if monthly_payment_cents == 0:
        return None
    return deposit_cents * validation.FULL_BP // monthly_payment_cents
