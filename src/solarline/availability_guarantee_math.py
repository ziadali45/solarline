"""Availability guarantee arithmetic in exact integer units.

Availability and shares are basis points (bp, 10_000 bp is 100%),
money is integer cents, energy is watt-hours (Wh), power is watts
(W) and periods are whole days or minutes as each name states.
Signed results stay signed: a shortfall below zero is a surplus
over the guarantee, a true-up below zero is a refund, and distance
to a termination threshold below zero means the threshold is
already crossed.  A rate whose denominator is absent returns
``None`` -- unknown -- and impossible combinations are refused,
never clamped back inside the contract.

The models are deliberately plain: excused downtime leaves the
chargeable total, grid outages leave both sides of the ratio,
liquidated damages and bonuses stop at their contractual caps
because the cap is the contract, and a cure period is the days
the shortfall needs at the agreed recovery rate.  Drafting and
disputing the guarantee itself belongs to the contract layer.
"""

from __future__ import annotations

from solarline import errors, validation

__all__ = [
    "availability_bonus_cents",
    "availability_trend_bp",
    "availability_true_up_cents",
    "cure_period_days",
    "excused_downtime_adjustment_bp",
    "force_majeure_exclusion_minutes",
    "grid_outage_carve_out_bp",
    "guarantee_reserve_cents",
    "guaranteed_availability_shortfall_bp",
    "liquidated_damages_cap_cents",
    "measurement_period_weighting_bp",
    "termination_threshold_distance_bp",
]

_MONTHS_PER_YEAR = 12
# A trend steeper than this per period is a data break, not a trend.
_MAX_TREND_BP = 5_000


def guaranteed_availability_shortfall_bp(guaranteed_bp: int, actual_bp: int) -> int:
    """Signed gap between guaranteed and actual availability.

    Positive is a shortfall the guarantor answers for; negative
    is headroom above the guarantee, kept for bonus arithmetic.
    """
    validation.require_bp("guaranteed_bp", guaranteed_bp)
    validation.require_bp("actual_bp", actual_bp)
    return guaranteed_bp - actual_bp


def excused_downtime_adjustment_bp(
    total_minutes: int, downtime_minutes: int, excused_minutes: int
) -> int | None:
    """Availability after excused downtime leaves the chargeable total.

    The period length stays whole -- the plant was still expected
    up -- only the blame for the excused minutes is removed.
    """
    validation.require_non_negative("total_minutes", total_minutes)
    validation.require_non_negative("downtime_minutes", downtime_minutes)
    validation.require_non_negative("excused_minutes", excused_minutes)
    if downtime_minutes > total_minutes or excused_minutes > downtime_minutes:
        raise errors.InputError("bad_value", "minutes must nest: excused <= downtime <= total")
    chargeable = downtime_minutes - excused_minutes
    return validation.ratio_bp(
        "up_minutes", total_minutes - chargeable, "total_minutes", total_minutes
    )


def liquidated_damages_cap_cents(
    shortfall_bp: int, damages_per_bp_cents: int, cap_cents: int
) -> int:
    """Liquidated damages for a shortfall, stopped at the cap.

    No shortfall means no damages; beyond the cap the contract,
    not the arithmetic, decides what else happens.
    """
    validation.require_range("shortfall_bp", shortfall_bp, -validation.FULL_BP, validation.FULL_BP)
    validation.require_positive("damages_per_bp_cents", damages_per_bp_cents)
    validation.require_non_negative("cap_cents", cap_cents)
    if shortfall_bp <= 0:
        return 0
    damages = shortfall_bp * damages_per_bp_cents
    return cap_cents if damages > cap_cents else damages


def availability_bonus_cents(
    actual_bp: int, guaranteed_bp: int, bonus_per_bp_cents: int, max_bonus_cents: int
) -> int:
    """Bonus for beating the guarantee, stopped at its ceiling.

    Only availability above the guarantee earns, and the ceiling
    is the contract's, applied openly rather than by clamping
    the availability figure itself.
    """
    validation.require_bp("actual_bp", actual_bp)
    validation.require_bp("guaranteed_bp", guaranteed_bp)
    validation.require_positive("bonus_per_bp_cents", bonus_per_bp_cents)
    validation.require_non_negative("max_bonus_cents", max_bonus_cents)
    excess_bp = actual_bp - guaranteed_bp
    if excess_bp <= 0:
        return 0
    bonus = excess_bp * bonus_per_bp_cents
    return max_bonus_cents if bonus > max_bonus_cents else bonus


def measurement_period_weighting_bp(
    first_availability_bp: int,
    first_days: int,
    second_availability_bp: int,
    second_days: int,
) -> int | None:
    """Day-weighted availability across two measurement periods.

    A short good month must not outweigh a long poor one, so each
    period counts in proportion to its length in days.
    """
    validation.require_bp("first_availability_bp", first_availability_bp)
    validation.require_bp("second_availability_bp", second_availability_bp)
    validation.require_non_negative("first_days", first_days)
    validation.require_non_negative("second_days", second_days)
    total_days = first_days + second_days
    if total_days == 0:
        return None
    weighted = first_availability_bp * first_days + second_availability_bp * second_days
    return weighted // total_days


def force_majeure_exclusion_minutes(
    downtime_minutes: int, force_majeure_minutes: int, already_excused_minutes: int
) -> int:
    """Chargeable downtime after force majeure minutes are excluded.

    Minutes already excused on another ground are not excluded
    twice; the overlap is added back before the subtraction.
    """
    validation.require_non_negative("downtime_minutes", downtime_minutes)
    validation.require_non_negative("force_majeure_minutes", force_majeure_minutes)
    validation.require_non_negative("already_excused_minutes", already_excused_minutes)
    if force_majeure_minutes > downtime_minutes:
        raise errors.InputError("bad_value", "force_majeure_minutes must not exceed downtime")
    if already_excused_minutes > force_majeure_minutes:
        raise errors.InputError(
            "bad_value", "already_excused_minutes must not exceed force majeure"
        )
    return downtime_minutes - (force_majeure_minutes - already_excused_minutes)


def grid_outage_carve_out_bp(
    total_minutes: int, downtime_minutes: int, grid_outage_minutes: int
) -> int | None:
    """Availability with grid outages carved out of both sides.

    Unlike excused downtime, a grid outage shrinks the period the
    plant is judged on: it could not export however healthy it
    was, so those minutes leave the denominator too.
    """
    validation.require_non_negative("total_minutes", total_minutes)
    validation.require_non_negative("downtime_minutes", downtime_minutes)
    validation.require_non_negative("grid_outage_minutes", grid_outage_minutes)
    if downtime_minutes > total_minutes or grid_outage_minutes > downtime_minutes:
        raise errors.InputError("bad_value", "minutes must nest: grid outage <= downtime <= total")
    judged_minutes = total_minutes - grid_outage_minutes
    up_minutes = judged_minutes - (downtime_minutes - grid_outage_minutes)
    return validation.ratio_bp("up_minutes", up_minutes, "judged_minutes", judged_minutes)


def availability_true_up_cents(paid_cents: int, final_cents: int) -> int:
    """Signed true-up between estimated and final guarantee sums.

    Positive is a further sum owed once the period is measured;
    negative is a refund of an estimate that overshot.
    """
    validation.require_non_negative("paid_cents", paid_cents)
    validation.require_non_negative("final_cents", final_cents)
    return final_cents - paid_cents


def guarantee_reserve_cents(annual_fee_cents: int, reserve_bp: int, months: int) -> int:
    """Reserve to hold against the guarantee for part of a year.

    The reserved share of the annual fee, pro-rated by whole
    months and rounded up so the reserve never falls short.
    """
    validation.require_non_negative("annual_fee_cents", annual_fee_cents)
    validation.require_bp("reserve_bp", reserve_bp)
    validation.require_range("months", months, 1, _MONTHS_PER_YEAR)
    return validation.ceil_div(
        annual_fee_cents * reserve_bp * months, validation.FULL_BP * _MONTHS_PER_YEAR
    )


def cure_period_days(shortfall_bp: int, recovery_bp_per_day: int) -> int:
    """Whole days to cure a shortfall at the agreed recovery rate.

    Part-days round up because the guarantee is only met once
    the full shortfall is recovered; no shortfall needs no cure.
    """
    validation.require_range("shortfall_bp", shortfall_bp, -validation.FULL_BP, validation.FULL_BP)
    validation.require_positive("recovery_bp_per_day", recovery_bp_per_day)
    if shortfall_bp <= 0:
        return 0
    return validation.ceil_div(shortfall_bp, recovery_bp_per_day)


def termination_threshold_distance_bp(actual_bp: int, termination_bp: int) -> int:
    """Signed distance from actual availability to termination.

    Positive is the margin still held; negative means actual
    availability is already below the termination threshold.
    """
    validation.require_bp("actual_bp", actual_bp)
    validation.require_bp("termination_bp", termination_bp)
    return actual_bp - termination_bp


def availability_trend_bp(current_bp: int, prior_bp: int, periods: int) -> int:
    """Signed availability trend per period, in bp.

    The change between two measurements spread over the periods
    between them; a steepening decline keeps its negative sign.
    """
    validation.require_bp("current_bp", current_bp)
    validation.require_bp("prior_bp", prior_bp)
    validation.require_positive("periods", periods)
    trend = (current_bp - prior_bp) // periods
    return validation.require_range("trend_bp", trend, -_MAX_TREND_BP, _MAX_TREND_BP)
