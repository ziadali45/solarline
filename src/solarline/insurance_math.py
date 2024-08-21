"""Insurance arithmetic for solar assets in exact integer cents.

Money is integer cents, rates are integer basis points where 10000
bp is 100 percent, capacity is watts and durations are whole days
or years as each model states. Shares whose denominator is absent
return None, reserves and recoveries that can run negative keep
their sign, and inputs outside a model's band are refused rather
than clamped into a plausible-looking answer.
"""

from __future__ import annotations

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "aggregate_limit_erosion_bp",
    "business_interruption_indemnity_cents",
    "claim_reserve_cents",
    "deductible_exposure_cents",
    "expected_loss_cents",
    "loss_ratio_bp",
    "parametric_payout_cents",
    "premium_per_mw_cents",
    "probable_maximum_loss_share_bp",
    "reinstatement_premium_cents",
    "risk_loading_cents",
    "subrogation_recovery_cents",
]


def premium_per_mw_cents(annual_premium_cents: int, capacity_w: int) -> int | None:
    """Annual premium normalised per megawatt of capacity, floored.

    Per-megawatt pricing is how brokers compare a rooftop fleet
    with a ground-mount plant. Capacity arrives in watts, so the
    premium scales by a million before dividing; unknown capacity
    has no denominator and returns None.
    """
    validation.require_non_negative("annual_premium_cents", annual_premium_cents)
    validation.require_non_negative("capacity_w", capacity_w)
    if capacity_w == 0:
        return None
    return annual_premium_cents * 1_000_000 // capacity_w


def deductible_exposure_cents(
    claim_cents: int, flat_deductible_cents: int, deductible_bp: int
) -> int:
    """Part of a claim the insured bears under a greater-of deductible.

    Many policies charge the greater of a flat sum or a share of
    the claim, but never more than the claim itself: a small loss
    inside the deductible is borne whole, not owed back.
    """
    validation.require_non_negative("claim_cents", claim_cents)
    validation.require_non_negative("flat_deductible_cents", flat_deductible_cents)
    validation.require_bp("deductible_bp", deductible_bp)
    share_cents = claim_cents * deductible_bp // 10000
    return min(claim_cents, max(flat_deductible_cents, share_cents))


def business_interruption_indemnity_cents(
    daily_revenue_cents: int,
    outage_days: int,
    waiting_days: int,
    indemnity_bp: int,
) -> int:
    """Indemnity for generation revenue lost while the plant is down.

    The waiting period is a time deductible: outage days inside
    it earn nothing, and only days beyond it are indemnified at
    the agreed share of daily revenue. A short outage inside the
    wait therefore pays zero, which is the clause working.
    """
    validation.require_non_negative("daily_revenue_cents", daily_revenue_cents)
    validation.require_non_negative("outage_days", outage_days)
    validation.require_non_negative("waiting_days", waiting_days)
    validation.require_bp("indemnity_bp", indemnity_bp)
    if outage_days <= waiting_days:
        return 0
    lost_cents = daily_revenue_cents * (outage_days - waiting_days)
    return lost_cents * indemnity_bp // 10000


def expected_loss_cents(exposure_cents: int, probability_bp: int, severity_bp: int) -> int:
    """Probability-weighted loss on an insured exposure, floored twice.

    Frequency applies first, then the share of exposure a typical
    event destroys, matching how underwriters build the figure:
    how often, then how bad. Each step floors on its own.
    """
    validation.require_non_negative("exposure_cents", exposure_cents)
    validation.require_bp("probability_bp", probability_bp)
    validation.require_bp("severity_bp", severity_bp)
    frequency_cents = exposure_cents * probability_bp // 10000
    return frequency_cents * severity_bp // 10000


def risk_loading_cents(expected_loss: int, loading_bp: int, expense_cents: int) -> int:
    """Loading added to expected loss for risk margin and expenses.

    The percentage loading covers volatility and profit; expenses
    are a flat cost of issuing and servicing the policy. Keeping
    them separate shows how much of the premium is risk and how
    much is overhead when the renewal is negotiated.
    """
    validation.require_non_negative("expected_loss", expected_loss)
    validation.require_bp("loading_bp", loading_bp, maximum=50000)
    validation.require_non_negative("expense_cents", expense_cents)
    return expected_loss * loading_bp // 10000 + expense_cents


def claim_reserve_cents(reported_cents: int, development_bp: int, paid_cents: int) -> int:
    """Reserve still held for a reported claim, signed.

    Reported claims develop upward as damage is surveyed, so the
    reserve is the developed estimate less what has already been
    paid. Overpayment drives it negative, a recovery to pursue,
    and that sign is kept instead of flooring at zero.
    """
    validation.require_non_negative("reported_cents", reported_cents)
    validation.require_bp("development_bp", development_bp, maximum=50000)
    validation.require_non_negative("paid_cents", paid_cents)
    developed_cents = reported_cents * (10000 + development_bp) // 10000
    return developed_cents - paid_cents


def subrogation_recovery_cents(
    paid_claim_cents: int, recovery_bp: int, recovery_costs_cents: int
) -> int:
    """Net recovery from the party whose fault caused the claim.

    The insurer recovers a share of what it paid, less the legal
    and expert costs of pursuing it. Costs can exceed a weak
    recovery, and the negative net is reported as it stands.
    """
    validation.require_non_negative("paid_claim_cents", paid_claim_cents)
    validation.require_bp("recovery_bp", recovery_bp)
    validation.require_non_negative("recovery_costs_cents", recovery_costs_cents)
    recovered_cents = paid_claim_cents * recovery_bp // 10000
    return recovered_cents - recovery_costs_cents


def parametric_payout_cents(
    trigger_units: int,
    measured_units: int,
    payout_per_unit_cents: int,
    cap_cents: int,
) -> int:
    """Payout when a measured index passes its trigger, capped.

    Parametric cover pays on the index itself, hail size or wind
    speed, not on surveyed damage: each unit beyond the trigger
    pays the stated rate until the cap. At or below the trigger
    nothing is owed, however unlucky the season felt.
    """
    validation.require_non_negative("trigger_units", trigger_units)
    validation.require_non_negative("measured_units", measured_units)
    validation.require_non_negative("payout_per_unit_cents", payout_per_unit_cents)
    validation.require_non_negative("cap_cents", cap_cents)
    if measured_units <= trigger_units:
        return 0
    payout_cents = (measured_units - trigger_units) * payout_per_unit_cents
    return min(payout_cents, cap_cents)


def aggregate_limit_erosion_bp(paid_claims_cents: int, aggregate_limit_cents: int) -> int | None:
    """Share of the aggregate limit already consumed by claims.

    Erosion past 10000 bp means claims have outrun the limit the
    policy was written with, which happens when defence costs sit
    outside it; the excess reports rather than trimming. A policy
    with no aggregate limit has no erosion to measure.
    """
    validation.require_non_negative("paid_claims_cents", paid_claims_cents)
    validation.require_non_negative("aggregate_limit_cents", aggregate_limit_cents)
    if aggregate_limit_cents == 0:
        return None
    return paid_claims_cents * 10000 // aggregate_limit_cents


def reinstatement_premium_cents(
    annual_premium_cents: int,
    claim_cents: int,
    limit_cents: int,
    reinstatement_bp: int,
) -> int | None:
    """Premium to restore a limit partly consumed by a claim.

    Reinstatement is pro-rata to the share of limit the claim
    used, scaled by the reinstatement rate and rounded up, since
    cover is restored in full from the moment of payment. With
    no limit stated the share is unknown and returns None.
    """
    validation.require_non_negative("annual_premium_cents", annual_premium_cents)
    validation.require_non_negative("claim_cents", claim_cents)
    validation.require_non_negative("limit_cents", limit_cents)
    validation.require_bp("reinstatement_bp", reinstatement_bp)
    if claim_cents > limit_cents and limit_cents:
        raise InputError("claim_over_limit", "claim_cents must not exceed limit_cents")
    if limit_cents == 0:
        return None
    pro_rata_cents = annual_premium_cents * claim_cents // limit_cents
    return validation.ceil_div(pro_rata_cents * reinstatement_bp, 10000)


def loss_ratio_bp(incurred_claims_cents: int, earned_premium_cents: int) -> int | None:
    """Incurred claims as bp of earned premium.

    A ratio above 10000 bp means the book paid out more than it
    took in, the plainest signal a renewal will harden. Premium
    not yet earned has no denominator, so the ratio is None
    rather than a misleading zero.
    """
    validation.require_non_negative("incurred_claims_cents", incurred_claims_cents)
    validation.require_non_negative("earned_premium_cents", earned_premium_cents)
    if earned_premium_cents == 0:
        return None
    return incurred_claims_cents * 10000 // earned_premium_cents


def probable_maximum_loss_share_bp(pml_cents: int, sum_insured_cents: int) -> int | None:
    """Probable maximum loss as a share of the sum insured.

    The PML is the worst credible single event, so it cannot
    exceed the sum insured; a larger figure contradicts the
    survey and is refused. No sum insured returns None.
    """
    return validation.ratio_bp("pml_cents", pml_cents, "sum_insured_cents", sum_insured_cents)
