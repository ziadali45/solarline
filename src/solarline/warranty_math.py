"""Warranty arithmetic for solar PV equipment cover.

Money is integer cents, ratios are integer basis points
(10000 bp = 100%), energy is watt-hours (Wh) where named and
durations are whole days.  Every model is stated in its docstring;
caps appear only where the domain itself imposes one, and signed
margins stay signed so overruns remain visible to planners.
"""

from solarline import validation
from solarline.errors import InputError

__all__ = [
    "claim_cover_remaining_cents",
    "claim_rate_bp",
    "cover_utilisation_bp",
    "deductible_split_cents",
    "expiry_risk_bp",
    "extended_warranty_price_cents",
    "failure_probability_bp_from_mtbf",
    "pro_rata_refund_cents",
    "replacement_cost_share_cents",
    "reserve_per_site_cents",
    "salvage_value_cents",
    "warranty_accrual_cents",
]


def claim_cover_remaining_cents(cover_limit_cents: int, claims_paid_cents: int) -> int:
    """Cover left under a claim limit, negative once it is exhausted.

    The signed remainder lets a portfolio rank policies by how far
    past their limit payments have already gone, rather than hiding
    every exhausted policy behind the same zero.
    """
    validation.require_non_negative("cover_limit_cents", cover_limit_cents)
    validation.require_non_negative("claims_paid_cents", claims_paid_cents)
    return cover_limit_cents - claims_paid_cents


def pro_rata_refund_cents(price_cents: int, term_days: int, elapsed_days: int) -> int:
    """Refund for the unused share of a prepaid warranty term.

    Value is consumed evenly over the term, so the refund follows
    the days still unused and truncates to whole cents.  Once the
    term has fully elapsed there is nothing left to refund, which
    is a domain floor of zero rather than a negative refund.
    """
    validation.require_non_negative("price_cents", price_cents)
    validation.require_positive("term_days", term_days)
    validation.require_non_negative("elapsed_days", elapsed_days)
    if elapsed_days >= term_days:
        return 0
    return price_cents * (term_days - elapsed_days) // term_days


def expiry_risk_bp(days_remaining: int, horizon_days: int) -> int:
    """Urgency of renewal as cover approaches expiry, in bp.

    Risk rises linearly across the planning horizon: at or beyond
    the horizon it is zero, on the expiry day it is full, and an
    already-expired policy stays at full risk.  Days remaining is
    signed, bounded to a century either way as a sanity band.
    """
    validation.require_range("days_remaining", days_remaining, -36_500, 36_500)
    validation.require_positive("horizon_days", horizon_days)
    if days_remaining <= 0:
        return 10_000
    if days_remaining >= horizon_days:
        return 0
    return (horizon_days - days_remaining) * 10_000 // horizon_days


def claim_rate_bp(claims: int, units_covered: int) -> int | None:
    """Share of covered units that produced a claim, in bp.

    Counted per unit rather than per policy so fleets of different
    sizes compare fairly.  No covered units leaves the rate unknown
    instead of reporting a flattering zero.
    """
    return validation.ratio_bp("claims", claims, "units_covered", units_covered)


def reserve_per_site_cents(total_reserve_cents: int, site_count: int) -> int | None:
    """Reserve each site must hold so the total is fully funded.

    Division rounds up: rounding down would leave the last site a
    cent short of the reserve the portfolio decided to hold.  A
    reserve with nowhere to sit is refused, while no reserve and
    no sites is simply unknown.
    """
    validation.require_non_negative("total_reserve_cents", total_reserve_cents)
    validation.require_non_negative("site_count", site_count)
    if site_count == 0:
        if total_reserve_cents > 0:
            raise InputError("bad_value", "total_reserve_cents given without sites")
        return None
    return validation.ceil_div(total_reserve_cents, site_count)


def deductible_split_cents(claim_cents: int, deductible_cents: int) -> tuple[int, int]:
    """Split a claim into (owner pays, insurer pays) at the deductible.

    The owner absorbs the claim up to the deductible and the insurer
    takes the rest, so a claim smaller than the deductible never
    reaches the insurer.  The two parts always sum to the claim.
    """
    validation.require_non_negative("claim_cents", claim_cents)
    validation.require_non_negative("deductible_cents", deductible_cents)
    owner_cents = min(claim_cents, deductible_cents)
    return owner_cents, claim_cents - owner_cents


def salvage_value_cents(original_cents: int, recovery_bp: int, removal_cents: int) -> int:
    """Net value recovered from a failed unit taken back under warranty.

    The recovered share of original value is reduced by the cost of
    removing and returning the unit.  The result stays signed: a
    unit whose removal costs more than its scrap value is a net
    cost, and planners should see that rather than a floored zero.
    """
    validation.require_non_negative("original_cents", original_cents)
    validation.require_bp("recovery_bp", recovery_bp)
    validation.require_non_negative("removal_cents", removal_cents)
    return original_cents * recovery_bp // 10_000 - removal_cents


def replacement_cost_share_cents(
    replacement_cents: int, manufacturer_share_bp: int
) -> tuple[int, int]:
    """Split replacement cost into (manufacturer, owner) shares.

    The manufacturer share truncates to whole cents and the owner
    takes the remainder, so the split always accounts for the full
    replacement cost with no cent created or lost to rounding.
    """
    validation.require_non_negative("replacement_cents", replacement_cents)
    validation.require_bp("manufacturer_share_bp", manufacturer_share_bp)
    manufacturer_cents = replacement_cents * manufacturer_share_bp // 10_000
    return manufacturer_cents, replacement_cents - manufacturer_cents


def warranty_accrual_cents(units: int, expected_claim_bp: int, average_claim_cents: int) -> int:
    """Expected warranty cost to accrue for a fleet of covered units.

    Expected claims are the fleet size scaled by the claim rate,
    each costed at the average claim.  The product is formed before
    dividing so small fleets do not lose their accrual to an early
    truncation of the expected claim count.
    """
    validation.require_non_negative("units", units)
    validation.require_bp("expected_claim_bp", expected_claim_bp)
    validation.require_non_negative("average_claim_cents", average_claim_cents)
    return units * expected_claim_bp * average_claim_cents // 10_000


def extended_warranty_price_cents(
    base_price_cents: int,
    extension_years: int,
    annual_rate_bp: int,
    risk_loading_bp: int,
) -> int:
    """Price of extending cover beyond the standard term.

    Each extension year is priced as a share of the equipment base
    price, then a risk loading is added on that subtotal.  Both
    stages truncate to whole cents in the order stated, matching
    how the price would be quoted line by line.
    """
    validation.require_non_negative("base_price_cents", base_price_cents)
    validation.require_positive("extension_years", extension_years)
    validation.require_bp("annual_rate_bp", annual_rate_bp)
    validation.require_bp("risk_loading_bp", risk_loading_bp)
    subtotal = base_price_cents * extension_years * annual_rate_bp // 10_000
    return subtotal + subtotal * risk_loading_bp // 10_000


def failure_probability_bp_from_mtbf(mtbf_days: int, horizon_days: int) -> int:
    """Chance a unit fails within a horizon, from its mean time between failures.

    Stated model: probability grows linearly with the horizon as a
    share of MTBF.  A probability cannot exceed certainty, so the
    result is capped at 10000 bp once the horizon reaches MTBF.
    """
    validation.require_positive("mtbf_days", mtbf_days)
    validation.require_non_negative("horizon_days", horizon_days)
    return min(10_000, horizon_days * 10_000 // mtbf_days)


def cover_utilisation_bp(claims_paid_cents: int, cover_limit_cents: int) -> int | None:
    """Share of the cover limit already consumed by claims, in bp.

    Utilisation may exceed 10000 bp when payments overrun the limit,
    and is reported as-is.  A zero limit with no claims is unknown;
    claims against no limit at all are refused as inconsistent.
    """
    validation.require_non_negative("claims_paid_cents", claims_paid_cents)
    validation.require_non_negative("cover_limit_cents", cover_limit_cents)
    if cover_limit_cents == 0:
        if claims_paid_cents > 0:
            raise InputError("bad_value", "claims_paid_cents given without a cover limit")
        return None
    return claims_paid_cents * 10_000 // cover_limit_cents
