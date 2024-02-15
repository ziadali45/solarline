"""Curtailment arithmetic for solar plants in exact integers.

Money is integer cents, rates are integer basis points where 10000
bp is 100 percent, power is watts and energy is watt-hours. Prices
are cents per kilowatt-hour, so energy values divide watt-hours by
1000 with the floor stated in each model. A share whose total is
absent returns None, signed headroom and trends keep their sign,
and out-of-range inputs are refused rather than clamped.
"""

from __future__ import annotations

from solarline import validation

__all__ = [
    "avoided_curtailment_wh",
    "compensation_value_cents",
    "curtailed_share_bp",
    "curtailment_cap_headroom_wh",
    "curtailment_trend_bp",
    "deemed_generation_wh",
    "dispatch_down_hours_x100",
    "export_limit_utilisation_bp",
    "grid_constraint_loss_cents",
    "instruction_compliance_bp",
    "negative_price_exposure_cents",
    "spill_value_cents",
]


def curtailed_share_bp(curtailed_wh: int, available_wh: int) -> int | None:
    """Curtailed energy as a share of what the plant could have made.

    Available energy is metered output plus curtailment, the only
    honest denominator; with none recorded the share is unknown.
    Curtailing more than was available is a contradiction.
    """
    return validation.ratio_bp("curtailed_wh", curtailed_wh, "available_wh", available_wh)


def compensation_value_cents(
    curtailed_wh: int, price_cents_per_kwh: int, compensation_bp: int
) -> int:
    """Grid-operator compensation for energy ordered off the system.

    The gross value of the curtailed kilowatt-hours floors first,
    then the contractual compensation share floors again, matching
    a settlement statement that prices energy before applying the
    percentage the operator agreed to underwrite.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    validation.require_bp("compensation_bp", compensation_bp)
    gross_cents = curtailed_wh * price_cents_per_kwh // 1000
    return gross_cents * compensation_bp // 10000


def dispatch_down_hours_x100(curtailed_wh: int, capacity_w: int) -> int | None:
    """Equivalent full-capacity hours lost, in hundredths of an hour.

    Dividing curtailed energy by nameplate watts restates scattered
    dispatch-down instructions as hours the whole plant stood idle,
    which compares fairly across sites of different sizes. Unknown
    capacity has no denominator and returns None.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("capacity_w", capacity_w)
    if capacity_w == 0:
        return None
    return curtailed_wh * 100 // capacity_w


def negative_price_exposure_cents(exported_wh: int, price_cents_per_kwh: int) -> int:
    """Cost of exporting through negative-price periods, as a positive sum.

    The price itself is signed and must sit at or below zero: a
    positive price is not negative-price exposure and is refused
    rather than quietly producing a negative cost. The magnitude
    is what the generator effectively paid to keep exporting.
    """
    validation.require_non_negative("exported_wh", exported_wh)
    validation.require_range("price_cents_per_kwh", price_cents_per_kwh, -100000, 0)
    return exported_wh * (-price_cents_per_kwh) // 1000


def curtailment_cap_headroom_wh(cap_bp: int, available_wh: int, curtailed_wh: int) -> int:
    """Energy still curtailable under a contractual cap, signed.

    Some connection agreements cap curtailment at a share of
    available energy; beyond the cap the operator pays in full.
    Headroom turns negative once the cap is breached, and that
    overrun stays visible instead of flooring at zero.
    """
    validation.require_bp("cap_bp", cap_bp)
    validation.require_non_negative("available_wh", available_wh)
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    cap_wh = available_wh * cap_bp // 10000
    return cap_wh - curtailed_wh


def deemed_generation_wh(metered_wh: int, curtailed_wh: int, deemed_bp: int) -> int:
    """Generation credited for payment: metered plus a deemed share.

    Contracts rarely credit every curtailed watt-hour, because the
    counterfactual output is modelled, not measured. The deemed
    share floors before it joins metered energy, so credited
    generation never exceeds what the model supports.
    """
    validation.require_non_negative("metered_wh", metered_wh)
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_bp("deemed_bp", deemed_bp)
    return metered_wh + curtailed_wh * deemed_bp // 10000


def grid_constraint_loss_cents(
    available_wh: int,
    export_limit_w: int,
    hours: int,
    price_cents_per_kwh: int,
) -> int:
    """Value of energy a fixed export limit physically cannot carry.

    The limit times the period length is the most energy that can
    leave the site; available energy beyond that ceiling is lost
    however bright the day. At or below the ceiling the loss is
    genuinely zero, which is a result, not a clamp.
    """
    validation.require_non_negative("available_wh", available_wh)
    validation.require_non_negative("export_limit_w", export_limit_w)
    validation.require_positive("hours", hours)
    validation.require_non_negative("price_cents_per_kwh", price_cents_per_kwh)
    carryable_wh = export_limit_w * hours
    if available_wh <= carryable_wh:
        return 0
    return (available_wh - carryable_wh) * price_cents_per_kwh // 1000


def export_limit_utilisation_bp(exported_wh: int, export_limit_w: int, hours: int) -> int | None:
    """How fully the export connection was used over a period.

    Exported energy against limit-times-hours shows whether a
    bigger connection would earn anything. Exporting beyond the
    physical ceiling contradicts the inputs and is refused; a
    zero limit or period leaves utilisation unknown.
    """
    validation.require_non_negative("export_limit_w", export_limit_w)
    validation.require_positive("hours", hours)
    ceiling_wh = export_limit_w * hours
    return validation.ratio_bp("exported_wh", exported_wh, "ceiling_wh", ceiling_wh)


def spill_value_cents(spilled_wh: int, reference_price_cents_per_kwh: int, discount_bp: int) -> int:
    """Value of spilled energy sold at a discount to reference price.

    Spill that a neighbour or electrolyser takes at short notice
    rarely earns the reference price. The gross value floors,
    then the discount share comes off, leaving what the spill
    actually recovered rather than what it might have earned.
    """
    validation.require_non_negative("spilled_wh", spilled_wh)
    validation.require_non_negative("reference_price_cents_per_kwh", reference_price_cents_per_kwh)
    validation.require_bp("discount_bp", discount_bp)
    gross_cents = spilled_wh * reference_price_cents_per_kwh // 1000
    return gross_cents * (10000 - discount_bp) // 10000


def curtailment_trend_bp(
    current_curtailed_wh: int,
    current_available_wh: int,
    prior_curtailed_wh: int,
    prior_available_wh: int,
) -> int | None:
    """Change in curtailed share between two periods, signed in bp.

    Each period's share floors on its own denominator before the
    subtraction, so a plant that grew is not credited with a
    curtailment improvement it did not earn. Either period having
    no available energy makes the trend unknown.
    """
    current_bp = curtailed_share_bp(current_curtailed_wh, current_available_wh)
    prior_bp = curtailed_share_bp(prior_curtailed_wh, prior_available_wh)
    if current_bp is None or prior_bp is None:
        return None
    return current_bp - prior_bp


def avoided_curtailment_wh(
    curtailed_wh: int,
    storage_capacity_wh: int,
    round_trip_bp: int,
    cycles: int,
) -> int:
    """Curtailed energy storage could have rescued, after losses.

    A battery can absorb at most its capacity per cycle, and only
    the round-trip share comes back out. Absorption is bounded by
    whichever is smaller, curtailed energy or cycling capacity;
    the recovered energy floors on the efficiency share.
    """
    validation.require_non_negative("curtailed_wh", curtailed_wh)
    validation.require_non_negative("storage_capacity_wh", storage_capacity_wh)
    validation.require_bp("round_trip_bp", round_trip_bp)
    validation.require_non_negative("cycles", cycles)
    absorbable_wh = min(curtailed_wh, storage_capacity_wh * cycles)
    return absorbable_wh * round_trip_bp // 10000


def instruction_compliance_bp(instructed_reduction_w: int, achieved_reduction_w: int) -> int | None:
    """Delivered reduction as bp of the reduction instructed.

    Over-delivery is real and reports above 10000 bp rather than
    being trimmed to a perfect score, because tripping extra
    inverters has its own cost. No instruction means compliance
    has no denominator and returns None.
    """
    validation.require_non_negative("instructed_reduction_w", instructed_reduction_w)
    validation.require_non_negative("achieved_reduction_w", achieved_reduction_w)
    if instructed_reduction_w == 0:
        return None
    return achieved_reduction_w * 10000 // instructed_reduction_w
