"""Contract renewal, churn and expansion arithmetic, exact integers.

Contracts are whole counts; fees are integer cents; rates and uplifts
are basis points (bp, 10_000 bp is 100%); days count from a stated
epoch, so a passed notice deadline reports negative days.  Net revenue
retention may exceed 100% and is not capped; a rate over no contracts
due is ``None`` (unknown), and contraction beyond the book is refused.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "average_contract_value_cents",
    "churn_rate_bp",
    "churned_value_cents",
    "contracts_at_risk_bp",
    "days_until_notice_deadline",
    "expansion_revenue_cents",
    "expected_renewed_value_cents",
    "net_revenue_retention_bp",
    "price_uplift_value_cents",
    "renewal_gap_bp",
    "renewal_rate_bp",
    "revenue_change_bp",
    "save_rate_bp",
    "uplifted_fee_cents",
    "weighted_renewal_score_bp",
]


def renewal_rate_bp(renewed: int, due_for_renewal: int) -> int | None:
    """Share of contracts reaching their date that signed again."""
    return validation.ratio_bp("renewed", renewed, "due_for_renewal", due_for_renewal)


def churn_rate_bp(churned: int, starting_contracts: int) -> int | None:
    """Share of the opening book lost over the period."""
    return validation.ratio_bp("churned", churned, "starting_contracts", starting_contracts)


def expansion_revenue_cents(base_revenue_cents: int, expansion_bp: int) -> int:
    """Extra revenue from existing contracts growing by a bp share."""
    validation.require_non_negative("base_revenue_cents", base_revenue_cents)
    validation.require_bp("expansion_bp", expansion_bp)
    return base_revenue_cents * expansion_bp // validation.FULL_BP


def days_until_notice_deadline(expiry_day: int, today_day: int, notice_days: int) -> int:
    """Signed days left to serve notice; negative means too late."""
    validation.require_non_negative("expiry_day", expiry_day)
    validation.require_non_negative("today_day", today_day)
    validation.require_range("notice_days", notice_days, 0, 365)
    return expiry_day - notice_days - today_day


def price_uplift_value_cents(monthly_fee_cents: int, uplift_bp: int, months: int) -> int:
    """What an uplift is worth over the months it will be charged."""
    validation.require_non_negative("monthly_fee_cents", monthly_fee_cents)
    validation.require_bp("uplift_bp", uplift_bp)
    validation.require_non_negative("months", months)
    return monthly_fee_cents * uplift_bp * months // validation.FULL_BP


def uplifted_fee_cents(current_fee_cents: int, uplift_bp: int) -> int:
    """Fee after an uplift: the whole fee plus its bp increase."""
    validation.require_non_negative("current_fee_cents", current_fee_cents)
    validation.require_bp("uplift_bp", uplift_bp)
    return current_fee_cents * (validation.FULL_BP + uplift_bp) // validation.FULL_BP


def expected_renewed_value_cents(
    contracts: int, average_fee_cents: int, renewal_probability_bp: int
) -> int:
    """Expected retained fees from a cohort at one renewal probability."""
    validation.require_non_negative("contracts", contracts)
    validation.require_non_negative("average_fee_cents", average_fee_cents)
    validation.require_bp("renewal_probability_bp", renewal_probability_bp)
    return contracts * average_fee_cents * renewal_probability_bp // validation.FULL_BP


def net_revenue_retention_bp(
    starting_cents: int, expansion_cents: int, contraction_cents: int
) -> int | None:
    """Retained revenue in bp of the opening book; may exceed 100%.

    Unknown over an empty book; contraction beyond the book refused.
    """
    validation.require_non_negative("starting_cents", starting_cents)
    validation.require_non_negative("expansion_cents", expansion_cents)
    validation.require_non_negative("contraction_cents", contraction_cents)
    retained = starting_cents + expansion_cents - contraction_cents
    if retained < 0:
        raise InputError("bad_value", "contraction must not exceed starting plus expansion")
    if starting_cents == 0:
        return None
    return retained * validation.FULL_BP // starting_cents


def contracts_at_risk_bp(at_risk: int, total_contracts: int) -> int | None:
    """Share of the book flagged as likely to leave."""
    return validation.ratio_bp("at_risk", at_risk, "total_contracts", total_contracts)


def average_contract_value_cents(total_value_cents: int, contracts: int) -> int | None:
    """Mean fee across the book; unknown when the book is empty."""
    validation.require_non_negative("total_value_cents", total_value_cents)
    validation.require_non_negative("contracts", contracts)
    return None if contracts == 0 else total_value_cents // contracts


def renewal_gap_bp(actual_renewal_bp: int, target_renewal_bp: int) -> int:
    """Signed distance from the renewal target; negative is short."""
    validation.require_bp("actual_renewal_bp", actual_renewal_bp)
    validation.require_bp("target_renewal_bp", target_renewal_bp)
    return actual_renewal_bp - target_renewal_bp


def churned_value_cents(churned_contracts: int, average_fee_cents: int) -> int:
    """Fee income walking away with the contracts that left."""
    validation.require_non_negative("churned_contracts", churned_contracts)
    validation.require_non_negative("average_fee_cents", average_fee_cents)
    return churned_contracts * average_fee_cents


def save_rate_bp(saved: int, cancellation_requests: int) -> int | None:
    """Share of would-be cancellations talked round at the desk."""
    return validation.ratio_bp("saved", saved, "cancellation_requests", cancellation_requests)


def revenue_change_bp(new_revenue_cents: int, old_revenue_cents: int) -> int | None:
    """Signed revenue movement in bp of the earlier figure.

    Truncated toward zero; unknown with no earlier revenue.
    """
    validation.require_non_negative("new_revenue_cents", new_revenue_cents)
    validation.require_non_negative("old_revenue_cents", old_revenue_cents)
    if old_revenue_cents == 0:
        return None
    movement = new_revenue_cents - old_revenue_cents
    magnitude = abs(movement) * validation.FULL_BP // old_revenue_cents
    return magnitude if movement >= 0 else -magnitude


def weighted_renewal_score_bp(renewal_bp: int, expansion_bp: int, satisfaction_bp: int) -> int:
    """Book health: renewal 60%, expansion and satisfaction 20% each."""
    validation.require_bp("renewal_bp", renewal_bp)
    validation.require_bp("expansion_bp", expansion_bp)
    validation.require_bp("satisfaction_bp", satisfaction_bp)
    return (6 * renewal_bp + 2 * expansion_bp + 2 * satisfaction_bp) // 10
