"""Community solar subscription allocation and bill-credit arithmetic.

Money is integer cents, ratios are integer basis points (bp, where ``FULL_BP`` is 100%),
subscribed capacity is watts (W) and energy is watt-hours (Wh). All arithmetic is exact integer
arithmetic; where a division cannot be exact the rounding direction is stated in the function
docstring, and credits and fees floor so a subscriber is never promised a fraction of a cent. A
ratio whose denominator is absent returns ``None`` -- unknown -- rather than a fabricated zero,
while a positive numerator against an absent denominator is a contradiction and is refused.
Balances and headroom stay signed: a negative value is a real shortfall, not an error to clamp
away.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "allocated_generation_wh",
    "average_subscription_w",
    "bill_credit_cents",
    "churn_bp",
    "credit_balance_wh",
    "credit_remaining_after_expiry_wh",
    "low_income_reserved_w",
    "low_income_shortfall_w",
    "net_benefit_cents",
    "oversubscription_bp",
    "savings_bp",
    "subscription_fee_cents",
    "subscription_share_bp",
    "transfer_fee_cents",
    "unsubscribed_capacity_w",
    "waitlist_clearance_months",
]


def allocated_generation_wh(total_generation_wh: int, subscriber_share_bp: int) -> int:
    """A subscriber's share of array generation for a billing period.

    Allocation follows the subscribed share of capacity, flooring to whole watt-hours so the sum
    of allocations never exceeds what the array actually generated.
    """
    validation.require_non_negative("total_generation_wh", total_generation_wh)
    validation.require_bp("subscriber_share_bp", subscriber_share_bp)
    return total_generation_wh * subscriber_share_bp // validation.FULL_BP


def subscription_share_bp(subscribed_w: int, array_capacity_w: int) -> int | None:
    """Subscribed capacity as a share of the whole array, in bp.

    A subscription larger than the array is a contradiction and is refused; an array of unknown
    size leaves the share unknown.
    """
    return validation.ratio_bp("subscribed_w", subscribed_w, "array_capacity_w", array_capacity_w)


def unsubscribed_capacity_w(array_capacity_w: int, subscribed_w: int) -> int:
    """Capacity still open to new subscribers, in watts.

    Signed on purpose: a negative value is exactly how far the array is over-subscribed, which a
    clamped zero would hide from whoever must stop selling subscriptions.
    """
    validation.require_non_negative("array_capacity_w", array_capacity_w)
    validation.require_non_negative("subscribed_w", subscribed_w)
    return array_capacity_w - subscribed_w


def bill_credit_cents(allocated_wh: int, credit_rate_cents_per_kwh: int) -> int:
    """Bill credit earned by allocated generation at a per-kWh rate.

    The watt-hour to kilowatt-hour conversion floors, so a part cent of credit is never issued
    against the subscriber's bill.
    """
    validation.require_non_negative("allocated_wh", allocated_wh)
    validation.require_non_negative("credit_rate_cents_per_kwh", credit_rate_cents_per_kwh)
    return allocated_wh * credit_rate_cents_per_kwh // 1_000


def subscription_fee_cents(subscribed_w: int, fee_cents_per_kw_per_month: int, months: int) -> int:
    """Subscription fee for a capacity held over whole months.

    Priced per subscribed kilowatt per month, flooring to whole cents once over the full term
    rather than month by month, so splitting a term never changes what the subscriber owes.
    """
    validation.require_non_negative("subscribed_w", subscribed_w)
    validation.require_non_negative("fee_cents_per_kw_per_month", fee_cents_per_kw_per_month)
    validation.require_non_negative("months", months)
    return subscribed_w * fee_cents_per_kw_per_month * months // 1_000


def net_benefit_cents(credit_cents: int, fee_cents: int) -> int:
    """What a subscriber gains after the fee is set against credits.

    Signed: a negative benefit means the subscription cost more than it credited this period,
    which must stay visible rather than floor at a flattering zero.
    """
    validation.require_non_negative("credit_cents", credit_cents)
    validation.require_non_negative("fee_cents", fee_cents)
    return credit_cents - fee_cents


def savings_bp(credit_cents: int, bill_without_cents: int) -> int | None:
    """Bill credit as a share of the bill without community solar.

    Credits may exceed the underlying bill, so savings above ``FULL_BP`` are reported uncapped.
    No bill and no credit is unknown; a credit against no bill at all is refused.
    """
    validation.require_non_negative("credit_cents", credit_cents)
    validation.require_non_negative("bill_without_cents", bill_without_cents)
    if bill_without_cents == 0:
        if credit_cents > 0:
            raise InputError("bad_value", "credit_cents given without a bill")
        return None
    return credit_cents * validation.FULL_BP // bill_without_cents


def credit_balance_wh(allocated_wh: int, usage_wh: int) -> int:
    """Banked credit after usage is set against allocation, in Wh.

    Positive is credit carried into the next period; negative is usage the allocation did not
    cover. Keeping both signs in one figure lets a ledger roll the balance forward unchanged.
    """
    validation.require_non_negative("allocated_wh", allocated_wh)
    validation.require_non_negative("usage_wh", usage_wh)
    return allocated_wh - usage_wh


def credit_remaining_after_expiry_wh(banked_wh: int, expiry_bp: int) -> int:
    """Banked credit left after a share of it expires unused.

    Expiry rules that void a fraction of old credit apply to the banked balance only; the
    remainder floors so expired energy is never partly resurrected by rounding.
    """
    validation.require_non_negative("banked_wh", banked_wh)
    validation.require_bp("expiry_bp", expiry_bp)
    return banked_wh * (validation.FULL_BP - expiry_bp) // validation.FULL_BP


def low_income_reserved_w(array_capacity_w: int, reserve_bp: int) -> int:
    """Capacity reserved for low-income subscribers, in watts.

    The reserve is a share of nameplate capacity, flooring so the reserved block never exceeds
    the share the programme promised.
    """
    validation.require_non_negative("array_capacity_w", array_capacity_w)
    validation.require_bp("reserve_bp", reserve_bp)
    return array_capacity_w * reserve_bp // validation.FULL_BP


def low_income_shortfall_w(required_reserved_w: int, enrolled_w: int) -> int:
    """Reserved capacity still unfilled by low-income enrolment.

    Signed: positive is enrolment still to recruit, negative means enrolment has passed the
    reserve requirement, and both matter for compliance reporting.
    """
    validation.require_non_negative("required_reserved_w", required_reserved_w)
    validation.require_non_negative("enrolled_w", enrolled_w)
    return required_reserved_w - enrolled_w


def waitlist_clearance_months(waitlisted_subscribers: int, admissions_per_month: int) -> int | None:
    """Whole months to admit everyone currently waitlisted.

    Rounds up, because a part month of admissions still takes that month to happen. An empty
    waitlist clears immediately; a waitlist with no admissions at all has no clearance date, so
    the answer is unknown rather than infinite.
    """
    validation.require_non_negative("waitlisted_subscribers", waitlisted_subscribers)
    validation.require_non_negative("admissions_per_month", admissions_per_month)
    if waitlisted_subscribers == 0:
        return 0
    if admissions_per_month == 0:
        return None
    return validation.ceil_div(waitlisted_subscribers, admissions_per_month)


def churn_bp(departed_subscribers: int, subscribers_at_start: int) -> int | None:
    """Share of subscribers who left during a period, in bp.

    More departures than subscribers at the start is a contradiction and is refused; no
    subscribers at the start leaves churn unknown.
    """
    return validation.ratio_bp(
        "departed_subscribers",
        departed_subscribers,
        "subscribers_at_start",
        subscribers_at_start,
    )


def average_subscription_w(subscribed_w: int, subscriber_count: int) -> int | None:
    """Mean subscribed capacity per subscriber, in watts, flooring.

    Subscribed watts with nobody subscribed are refused as inconsistent; no watts and no
    subscribers is simply unknown.
    """
    validation.require_non_negative("subscribed_w", subscribed_w)
    validation.require_non_negative("subscriber_count", subscriber_count)
    if subscriber_count == 0:
        if subscribed_w > 0:
            raise InputError("bad_value", "subscribed_w given without subscribers")
        return None
    return subscribed_w // subscriber_count


def oversubscription_bp(subscribed_w: int, array_capacity_w: int) -> int | None:
    """Subscribed capacity against array capacity, in bp, uncapped.

    Unlike a share, this ratio is meant to pass ``FULL_BP``: that is the over- subscription a
    programme must see. No capacity and no subscriptions is unknown; subscriptions against no
    array are refused.
    """
    validation.require_non_negative("subscribed_w", subscribed_w)
    validation.require_non_negative("array_capacity_w", array_capacity_w)
    if array_capacity_w == 0:
        if subscribed_w > 0:
            raise InputError("bad_value", "subscribed_w given without an array")
        return None
    return subscribed_w * validation.FULL_BP // array_capacity_w


def transfer_fee_cents(
    subscription_value_cents: int,
    transfer_fee_bp: int,
    flat_fee_cents: int,
) -> int:
    """Fee to transfer a subscription to another household.

    A share of the subscription's remaining value plus a flat administration fee; the share
    floors to whole cents before the flat fee is added, matching an itemised quote.
    """
    validation.require_non_negative("subscription_value_cents", subscription_value_cents)
    validation.require_bp("transfer_fee_bp", transfer_fee_bp)
    validation.require_non_negative("flat_fee_cents", flat_fee_cents)
    return subscription_value_cents * transfer_fee_bp // validation.FULL_BP + flat_fee_cents
